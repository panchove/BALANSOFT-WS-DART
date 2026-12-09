"""Rutas de pesaje (weighing).

Reglas de negocio críticas:
- Creación inline (get-or-create) para vehículo, remolque, transporte, conductor,
  producto, almacén, balanza y tercero.
- Un camión no puede tener dos boletos PENDIENTE a la vez (400).
- Pesaje manual y anulación solo para el rol ADMIN (403).
- Anulación con motivo obligatorio; libera el vehículo si estaba PENDIENTE.
- Número de boleto secuencial (prefijo configurable) que nunca se reutiliza.
"""

from __future__ import annotations

import asyncio
import logging
import os
import uuid
from datetime import UTC, datetime

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
)
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, or_, select, true
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_empresa, get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.core.hardware import obtener_hardware_id
from app.core.i18n import resolve_lang
from app.core.license_client import LicenseInfo, get_license_client
from app.core.monitoring import inc_pesaje_anulado, inc_pesaje_cerrado, inc_pesaje_creado
from app.core.scale_session import get_scale_session_manager
from app.models import (
    Almacen,
    Balanza,
    BoletoPesaje,
    Camion,
    Categoria,
    Conductor,
    Empresa,
    IdentidadLocal,
    ImagenPesaje,
    Kardex,
    Producto,
    Remolque,
    Tercero,
    Transporte,
    Usuario,
)
from app.schemas import (
    BoletoEdicionOut,
    WeighingAnular,
    WeighingClose,
    WeighingCreate,
    WeighingOut,
    WeighingUpdate,
)
from app.services.ticket_service import generar_ticket_pdf, generar_ticket_txt
from app.services.weighing_service import WeighingService

router = APIRouter(prefix="/api/v1/weighing", tags=["Weighing"])

log = logging.getLogger(__name__)

_SERVICE = WeighingService()

# Roles válidos: ADMIN / OPERADOR / AUDITOR (CHECK de usuarios.rol). El antiguo
# "SUPERVISOR" no existe en la BD y nunca podía coincidir; se retira.
_PERMISOS_PESO_MANUAL = frozenset({"ADMIN"})
_PERMISOS_ANULACION = frozenset({"ADMIN"})


def _es_admin(user: Usuario) -> bool:
    """Solo el ADMIN de la cuenta queda exento del tope de ediciones (RB edición)."""
    return getattr(user, "rol", None) == "ADMIN"


def _verificar_peso_manual(es_manual: bool, user: Usuario) -> None:
    """Solo ADMIN puede registrar pesos manualmente."""
    if es_manual and user.rol not in _PERMISOS_PESO_MANUAL:
        raise HTTPException(
            status_code=403,
            detail="No tiene permisos para registrar pesajes en modo manual.",
        )


def _verificar_anulacion(user: Usuario) -> None:
    """Solo ADMIN puede anular boletos."""
    if user.rol not in _PERMISOS_ANULACION:
        raise HTTPException(
            status_code=403,
            detail="No tiene permisos para anular boletos.",
        )


def _resolve_to_weighing_out(p: BoletoPesaje) -> WeighingOut:
    return WeighingOut.model_validate(p)


async def _enriquecer_pesajes_lista(
    db: AsyncSession, pesajes: list[BoletoPesaje]
) -> list[BoletoPesaje]:
    """Resuelve los nombres legibles de una página de boletos con 8 consultas.

    `_enriquecer_pesaje_ticket` está pensado para **un** boleto (impresión,
    PDF, cierre) y lanza hasta 10 consultas por registro. Reutilizarlo en
    `/list` y `/pendientes` convertía una página de 100 boletos en ~1000
    idas y vueltas a PostgreSQL: medido con 50k boletos, el endpoint se iba a
    ~450 ms p50 solo por eso, y con fila por fila el costo escala con el
    `limit` en vez de con la página.

    Aquí se resuelven **una vez por página** y solo los campos que
    `WeighingOut` serializa (el resto —color, categoría, tara— es exclusivo
    del ticket AVANZADO y no se pierde: `_enriquecer_pesaje_ticket` sigue
    siendo el camino de los endpoints de un solo boleto).

    Todos los catálogos se filtran por `id_empresa`: el tenant lo decide el
    contexto autenticado, nunca el cliente.
    """
    if not pesajes:
        return pesajes

    id_empresa = pesajes[0].id_empresa

    async def _por_id(model, columna, valores):
        """Mapea `valor -> entidad` con una sola consulta (`IN (...)`)."""
        if not valores:
            return {}
        filas = (
            (
                await db.execute(
                    select(model).where(
                        columna.in_(valores), model.id_empresa == id_empresa
                    )
                )
            )
            .scalars()
            .all()
        )
        return {getattr(f, columna.key): f for f in filas}  # type: ignore[attr-defined]

    productos = await _por_id(
        Producto, Producto.id_producto, {p.id_producto for p in pesajes if p.id_producto}
    )
    conductores = await _por_id(
        Conductor, Conductor.cedula_dni, {p.id_conductor for p in pesajes if p.id_conductor}
    )
    transportes = await _por_id(
        Transporte, Transporte.id_transporte,
        {p.id_transporte for p in pesajes if p.id_transporte},
    )
    almacenes = await _por_id(
        Almacen, Almacen.id_almacen, {p.id_almacen for p in pesajes if p.id_almacen}
    )
    balanzas = await _por_id(
        Balanza, Balanza.id_balanza, {p.id_balanza for p in pesajes if p.id_balanza}
    )
    terceros = await _por_id(
        Tercero, Tercero.id_tercero, {p.id_tercero for p in pesajes if p.id_tercero}
    )
    remolques = await _por_id(
        Remolque, Remolque.id_remolque, {p.id_remolque for p in pesajes if p.id_remolque}
    )

    # Movimiento de kardex (10 INGRESO / 60 DESPACHO) por boleto: una sola
    # consulta para toda la página, filtrada por `id_empresa`. Alimenta el
    # filtro INGRESOS / DESPACHOS de la lista y el chip de movimiento; sin
    # esto el listado obligaría a consultar kardex fila por fila (N+1).
    kardex_por_boleto: dict[uuid.UUID, int] = {}
    boletos_pagina = {p.boleto for p in pesajes}
    if boletos_pagina:
        filas_kardex = (
            await db.execute(
                select(Kardex.boleto, Kardex.id_movimiento)
                .where(
                    Kardex.boleto.in_(boletos_pagina),
                    Kardex.id_empresa == id_empresa,
                )
                .order_by(Kardex.created_at.asc())
            )
        ).all()
        # El movimiento vigente es el ÚLTIMO asiento del boleto (al anular un
        # CERRADO se registra el contra-asiento inverso, que pasa a mandar).
        for boleto, id_movimiento in filas_kardex:
            kardex_por_boleto[boleto] = id_movimiento

    for p in pesajes:
        prod = productos.get(p.id_producto)
        if prod is not None:
            p.producto_nombre = prod.nombre  # type: ignore[attr-defined]
        cond = conductores.get(p.id_conductor)
        if cond is not None:
            nom = (cond.nombre_completo or "").strip()
            p.conductor_nombre = f"{nom} ({cond.cedula_dni})" if nom else cond.cedula_dni  # type: ignore[attr-defined]
        trans = transportes.get(p.id_transporte)
        if trans is not None:
            p.transporte_nombre = trans.razon_social  # type: ignore[attr-defined]
        alm = almacenes.get(p.id_almacen)
        if alm is not None:
            p.almacen_nombre = alm.nombre  # type: ignore[attr-defined]
        bal = balanzas.get(p.id_balanza)
        if bal is not None:
            p.balanza_nombre = bal.descripcion  # type: ignore[attr-defined]
        terc = terceros.get(p.id_tercero)
        if terc is not None:
            p.tercero_nombre = terc.razon_social  # type: ignore[attr-defined]
        rem = remolques.get(p.id_remolque)
        if rem is not None:
            p.remolque_placa = rem.placa  # type: ignore[attr-defined]
    for p in pesajes:
        p.kardex_mov = kardex_por_boleto.get(p.boleto)  # type: ignore[attr-defined]
    return pesajes


@router.post("/create", response_model=WeighingOut)
async def create_weighing(
    payload: WeighingCreate,
    request: Request,
    current_user: Usuario = Depends(get_current_user),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> WeighingOut:
    _verificar_peso_manual(payload.es_peso_manual, current_user)

    # Validar licencia contra el LM con caché por turno y sin bloquear el event
    # loop: la llamada al LM es síncrona y el WServer corre con un solo worker,
    # así que se ejecuta en un hilo. Si el LM no responde y no hay validación
    # reciente, se DEGRADA con el estado cacheado en BD (offline-first) en lugar
    # de tumbar la estación: el login/panel re-validan en vivo cuando hay red.
    lic_info: LicenseInfo | None = None
    if empresa.licencia_key:
        identidad = (
            await db.execute(
                select(IdentidadLocal).where(IdentidadLocal.id == true())
            )
        ).scalar_one_or_none()
        hardware_id = (
            identidad.hardware_id if identidad else None
        ) or obtener_hardware_id()
        client = get_license_client()
        info = await asyncio.to_thread(
            client.validate_cached,
            empresa.licencia_key,
            hardware_id,
            product_code=settings.license_product_code,
        )
        if info is None:
            log.warning(
                "Licencia %s sin verificar en LM al registrar entrada; "
                "se usa estado cacheado (tier=%s, status=%s)",
                empresa.licencia_key,
                empresa.licencia_tier,
                empresa.licencia_status,
            )
            lic_info = LicenseInfo(
                valid=(empresa.licencia_status or "").upper()
                in ("ACTIVE", "ACTIVA", "VIGENTE", "AVAILABLE"),
                tier=empresa.licencia_tier,
                status=empresa.licencia_status,
            )
        else:
            lic_info = LicenseInfo(
                valid=info.valid, tier=info.tier, status=info.status
            )
            if not info.valid:
                raise HTTPException(
                    status_code=403,
                    detail=f"Licencia inválida o expirada: {info.message}",
                )

    pesaje = await _SERVICE.create(
        db,
        empresa,
        payload,
        licencia=lic_info,
        creado_por=current_user.nombre,
        id_usuario=current_user.id_usuario,
        ip=request.client.host if request.client else None,
    )
    tier = (empresa.licencia_tier or "DEMO").upper()
    inc_pesaje_creado(tier)
    pesaje = await _enriquecer_pesaje_ticket(db, pesaje)
    return _resolve_to_weighing_out(pesaje)


def _es_uuid(val: str) -> uuid.UUID | None:
    try:
        return uuid.UUID(str(val).strip())
    except (ValueError, AttributeError):
        return None


def guardar_media_boleto(
    boleto: uuid.UUID, datos: bytes, *, tipo: str, ext: str = ".jpg"
) -> str:
    """Escribe ``datos`` en ``media/<boleto>/<tipo>_<hex><ext>`` y devuelve la URL.

    Reutilizado por la subida de imágenes del formulario de pesaje y por la
    captura de placa desde una cámara IP (mismo destino, mismo contrato).
    """
    dest_dir = os.path.join(settings.media_dir, str(boleto))
    os.makedirs(dest_dir, exist_ok=True)
    if not ext.startswith("."):
        ext = f".{ext}"
    filename = f"{tipo}_{uuid.uuid4().hex[:12]}{ext}"
    with open(os.path.join(dest_dir, filename), "wb") as f:
        f.write(datos)
    return f"/media/{boleto}/{filename}"


async def marcar_fotos_placa_si_aplica(
    db: AsyncSession, pesaje: BoletoPesaje, tipo: str
) -> bool:
    """Marca ``fotos_placa_tomadas`` cuando llega una imagen de placa.

    Invariante "una sola vez por boleto": la primera imagen de placa (en la
    entrada o en la salida) fija el flag; una vez fijado no se vuelve a pedir
    en la otra pesada. Devuelve ``True`` si el flag cambió en esta llamada.
    """
    if tipo != "placa" or pesaje.fotos_placa_tomadas:
        return False
    pesaje.fotos_placa_tomadas = True
    return True


async def _buscar_pesaje(
    db: AsyncSession, id_empresa: uuid.UUID, identificador: str
) -> BoletoPesaje | None:
    identificador = str(identificador).strip()
    u = _es_uuid(identificador)
    if u is not None:
        stmt = select(BoletoPesaje).where(
            BoletoPesaje.id_empresa == id_empresa,
            or_(BoletoPesaje.boleto == u, BoletoPesaje.numero_boleto == identificador),
        )
    else:
        stmt = select(BoletoPesaje).where(
            BoletoPesaje.id_empresa == id_empresa,
            BoletoPesaje.numero_boleto == identificador,
        )
    return (await db.execute(stmt)).scalar_one_or_none()


@router.post("/close/{boleto}", response_model=WeighingOut)
async def close_weighing(
    boleto: str,
    payload: WeighingClose,
    request: Request,
    current_user: Usuario = Depends(get_current_user),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> WeighingOut:
    _verificar_peso_manual(payload.es_peso_manual, current_user)
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    pesaje_cerrado = await _SERVICE.close(
        db,
        empresa,
        pesaje.boleto,
        payload,
        salida_por=current_user.nombre,
        id_usuario=current_user.id_usuario,
        ip=request.client.host if request.client else None,
    )
    tier = (empresa.licencia_tier or "DEMO").upper()
    inc_pesaje_cerrado(tier)
    pesaje_cerrado = await _enriquecer_pesaje_ticket(db, pesaje_cerrado)
    out = _resolve_to_weighing_out(pesaje_cerrado)
    advertencia = getattr(pesaje_cerrado, "_advertencia_tolerancia", None)
    if advertencia:
        out.advertencia_tolerancia = advertencia
    return out


@router.put("/{boleto}/anular", response_model=WeighingOut)
async def anular_weighing(
    boleto: str,
    payload: WeighingAnular,
    request: Request,
    current_user: Usuario = Depends(get_current_user),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> WeighingOut:
    _verificar_anulacion(current_user)
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    pesaje_anulado = await _SERVICE.anular(
        db,
        empresa,
        pesaje.boleto,
        payload,
        anulado_por=current_user.nombre,
        id_usuario=current_user.id_usuario,
        ip=request.client.host if request.client else None,
    )
    tier = (empresa.licencia_tier or "DEMO").upper()
    inc_pesaje_anulado(tier)
    pesaje_anulado = await _enriquecer_pesaje_ticket(db, pesaje_anulado)
    return _resolve_to_weighing_out(pesaje_anulado)


@router.get("/pendientes", response_model=list[WeighingOut])
async def list_pendientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> list[WeighingOut]:
    rows = await _SERVICE.pendientes(db, empresa, skip=skip, limit=limit)
    rows = await _enriquecer_pesajes_lista(db, rows)
    return [_resolve_to_weighing_out(r) for r in rows]


@router.get("/list", response_model=list[WeighingOut])
async def list_weighings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    vehicle_id: str | None = None,
    estado: str | None = None,
    kardex_mov: int | None = Query(
        None,
        ge=0,
        le=99,
        description=(
            "Segmenta por movimiento de kardex (10 = ingreso / 60 = despacho): "
            "solo CERRADO/MODIFICADO con asiento de kardex; nunca ANULADO ni PENDIENTE."
        ),
    ),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> list[WeighingOut]:
    rows, _total = await _SERVICE.list(
        db,
        empresa,
        skip=skip,
        limit=limit,
        date_from=date_from,
        date_to=date_to,
        vehicle_id=vehicle_id,
        estado=estado,
        kardex_mov=kardex_mov,
    )
    rows = await _enriquecer_pesajes_lista(db, rows)
    return [_resolve_to_weighing_out(r) for r in rows]


@router.get("/resumen")
async def resumen_movimiento(
    kardex_mov: int = Query(..., ge=0, le=99, description="10 = ingreso / 60 = despacho"),
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """KPI de una segmentación de kardex sobre el filtro completo.

    Devuelve ``{"kardex_mov", "total_boletos", "total_kg"}`` con la suma de
    ``peso_neto`` de todos los boletos que cumplen (no solo la página visible).
    """
    return await _SERVICE.resumen_movimiento(
        db, empresa, kardex_mov=kardex_mov, date_from=date_from, date_to=date_to
    )


@router.get("/boleto/{boleto}", response_model=WeighingOut)
async def get_weighing_by_boleto(
    boleto: str,
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> WeighingOut:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    pesaje = await _enriquecer_pesaje_ticket(db, pesaje)
    return _resolve_to_weighing_out(pesaje)


async def _enriquecer_pesaje_ticket(db: AsyncSession, pesaje: BoletoPesaje) -> BoletoPesaje:
    """Resuelve entidades relacionadas con nombres, códigos y datos de catálogo
    para evitar imprimir UUIDs y para que el ticket AVANZADO refleje TODO el
    formulario y sus entidades maestro (empresa, tercero, conductor, transporte,
    remolque, categoría, producto, almacén, balanza) más los registros de
    control derivados (kardex, sincronización).

    Popula atributos dinámicos en el objeto; ``WeighingOut`` solo serializa sus
    campos fijos, así que estos extras los consume el render del ticket.
    """
    if pesaje.id_remolque and not getattr(pesaje, "placa_remolque", None):
        rem = (await db.execute(select(Remolque).where(Remolque.id_remolque == pesaje.id_remolque))).scalar_one_or_none()
        if rem:
            pesaje.placa_remolque = rem.placa  # type: ignore[attr-defined]
            pesaje.remolque_placa = rem.placa  # type: ignore[attr-defined]
            pesaje.tipo_remolque = rem.tipo_remolque  # type: ignore[attr-defined]
            pesaje.tara_habitual = rem.tara_habitual  # type: ignore[attr-defined]
    if pesaje.id_producto:
        prod = (await db.execute(select(Producto).where(Producto.id_producto == pesaje.id_producto))).scalar_one_or_none()
        if prod and not getattr(pesaje, "producto", None):
            pesaje.producto_nombre = prod.nombre  # type: ignore[attr-defined]
            pesaje.producto_codigo = prod.codigo  # type: ignore[attr-defined]
            pesaje.producto_unidad = prod.unidad_medida  # type: ignore[attr-defined]
            pesaje.producto_kardex = bool(prod.es_kardex)  # type: ignore[attr-defined]
            if prod.id_categoria and not getattr(pesaje, "categoria_nombre", None):
                cat = (await db.execute(select(Categoria).where(Categoria.id_categoria == prod.id_categoria))).scalar_one_or_none()
                if cat:
                    pesaje.categoria_nombre = cat.nombre  # type: ignore[attr-defined]
                    pesaje.categoria_codigo = cat.codigo  # type: ignore[attr-defined]
    if pesaje.id_conductor and not getattr(pesaje, "conductor", None):
        cond = (await db.execute(select(Conductor).where(Conductor.cedula_dni == pesaje.id_conductor))).scalar_one_or_none()
        if cond:
            nom = (cond.nombre_completo or "").strip()
            display = f"{nom} ({cond.cedula_dni})" if nom else cond.cedula_dni
            pesaje.conductor = display  # type: ignore[attr-defined]
            pesaje.conductor_nombre = display  # type: ignore[attr-defined]
            pesaje.conductor_cedula = cond.cedula_dni  # type: ignore[attr-defined]
            pesaje.conductor_telefono = cond.telefono  # type: ignore[attr-defined]
            pesaje.conductor_licencia = cond.licencia_conducir  # type: ignore[attr-defined]
    if pesaje.id_transporte and not getattr(pesaje, "transporte", None):
        t = (await db.execute(select(Transporte).where(Transporte.id_transporte == pesaje.id_transporte))).scalar_one_or_none()
        if t:
            pesaje.transporte = t.razon_social  # type: ignore[attr-defined]
            pesaje.transporte_nombre = t.razon_social  # type: ignore[attr-defined]
            pesaje.transporte_codigo = t.codigo  # type: ignore[attr-defined]
            pesaje.transporte_rif = t.identificacion_fiscal  # type: ignore[attr-defined]
    if pesaje.id_tercero and not getattr(pesaje, "razon_social", None):
        terc = (await db.execute(select(Tercero).where(Tercero.id_tercero == pesaje.id_tercero))).scalar_one_or_none()
        if terc:
            pesaje.razon_social = terc.razon_social  # type: ignore[attr-defined]
            pesaje.tercero_nombre = terc.razon_social  # type: ignore[attr-defined]
            pesaje.tercero_codigo = terc.codigo  # type: ignore[attr-defined]
            pesaje.tercero_rif = terc.identificacion_fiscal  # type: ignore[attr-defined]
    if pesaje.id_almacen and not getattr(pesaje, "almacen", None):
        alm = (await db.execute(select(Almacen).where(Almacen.id_almacen == pesaje.id_almacen))).scalar_one_or_none()
        if alm:
            pesaje.almacen = alm.nombre  # type: ignore[attr-defined]
            pesaje.almacen_nombre = alm.nombre  # type: ignore[attr-defined]
            pesaje.almacen_codigo = alm.codigo  # type: ignore[attr-defined]
            pesaje.almacen_capacidad = alm.capacidad_max_ton  # type: ignore[attr-defined]
            pesaje.almacen_stock = alm.stock_actual_ton  # type: ignore[attr-defined]
    if pesaje.id_balanza and not getattr(pesaje, "balanza_desc", None):
        bal = (await db.execute(select(Balanza).where(Balanza.id_balanza == pesaje.id_balanza))).scalar_one_or_none()
        if bal:
            pesaje.balanza_desc = bal.descripcion  # type: ignore[attr-defined]
            pesaje.balanza_nombre = bal.descripcion  # type: ignore[attr-defined]
            pesaje.balanza_codigo = bal.codigo  # type: ignore[attr-defined]
            pesaje.balanza_capacidad = bal.capacidad_max  # type: ignore[attr-defined]
            pesaje.balanza_division = bal.division  # type: ignore[attr-defined]
    # Color del camión desde el catálogo (por placa): lo usa el ticket AVANZADO.
    if pesaje.id_vehiculo and not getattr(pesaje, "color_camion", None):
        color = (
            await db.execute(
                select(Camion.color).where(
                    func.upper(Camion.placa) == pesaje.id_vehiculo.strip().upper(),
                    Camion.id_empresa == pesaje.id_empresa,
                )
            )
        ).scalar_one_or_none()
        if color:
            pesaje.color_camion = color  # type: ignore[attr-defined]
    # Movimiento de kardex derivado del boleto (se registra al completar el ciclo).
    if not getattr(pesaje, "kardex_mov", None):
        k = (
            await db.execute(
                select(Kardex)
                .where(Kardex.boleto == pesaje.boleto, Kardex.id_empresa == pesaje.id_empresa)
                .order_by(Kardex.created_at.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if k:
            pesaje.kardex_mov = k.id_movimiento  # type: ignore[attr-defined]
            pesaje.kardex_valor = k.valor  # type: ignore[attr-defined]
    return pesaje


@router.get("/{boleto}/pdf")
async def get_weighing_pdf(
    boleto: str,
    request: Request,
    idioma: str | None = Query(default=None),
    copias: int = Query(default=1, ge=1, le=10),
    tamano_papel: str = Query(default="Letter"),
    orientacion: str = Query(default="portrait"),
    mostrar_encabezado: bool = Query(default=True),
    mostrar_detalles: bool = Query(default=True),
    mostrar_qr: bool = Query(
        default=True,
        description="Imprime el bloque QR del boleto (lo configura la estación en Diseño de ticket)",
    ),
    tipo_ticket: str = Query(default="simple"),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> Response:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    pesaje = await _enriquecer_pesaje_ticket(db, pesaje)
    lang = resolve_lang(request, idioma, empresa.idioma)
    return generar_ticket_pdf(
        pesaje,
        empresa=empresa,
        copias=copias,
        tamano_papel=tamano_papel,
        orientacion=orientacion,
        mostrar_encabezado=mostrar_encabezado,
        mostrar_detalles=mostrar_detalles,
        idioma=lang,
        tipo_ticket=tipo_ticket,
        mostrar_qr=mostrar_qr,
    )


@router.get("/{boleto}/txt")
async def get_weighing_txt(
    boleto: str,
    request: Request,
    idioma: str | None = Query(default=None),
    tipo_ticket: str = Query(default="simple"),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> Response:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    pesaje = await _enriquecer_pesaje_ticket(db, pesaje)
    lang = resolve_lang(request, idioma, empresa.idioma)
    return generar_ticket_txt(pesaje, empresa=empresa, idioma=lang, tipo_ticket=tipo_ticket)


@router.get("/{boleto}/export")
async def get_weighing_export(
    boleto: str,
    request: Request,
    idioma: str | None = Query(default=None),
    tipo_ticket: str = Query(default="simple"),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Descarga el boleto en el formato configurado en la empresa.

    Es la ruta que usa la app cuando el usuario no elige formato: aplica
    ``empresas.formato_ticket`` (PDF por defecto) —REQ-FN-CFG-004.
    """
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    pesaje = await _enriquecer_pesaje_ticket(db, pesaje)
    lang = resolve_lang(request, idioma, empresa.idioma)
    if (empresa.formato_ticket or "PDF").upper() == "TXT":
        return generar_ticket_txt(pesaje, empresa=empresa, idioma=lang, tipo_ticket=tipo_ticket)
    return generar_ticket_pdf(pesaje, empresa=empresa, idioma=lang, tipo_ticket=tipo_ticket)


@router.put("/{boleto}", response_model=WeighingOut)
async def update_weighing(
    boleto: str,
    payload: WeighingUpdate,
    request: Request,
    idioma: str | None = None,
    current_user: Usuario = Depends(get_current_user),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> WeighingOut:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    lang = resolve_lang(request, idioma, empresa.idioma)
    pesaje_actualizado = await _SERVICE.update(
        db,
        empresa,
        pesaje.boleto,
        payload,
        modificado_por=current_user.nombre,
        id_usuario=current_user.id_usuario,
        ip=request.client.host if request.client else None,
        es_admin=_es_admin(current_user),
        rol_usuario=getattr(current_user, "rol", None),
        justificacion=payload.justificacion,
        idioma=lang,
    )
    pesaje_actualizado = await _enriquecer_pesaje_ticket(db, pesaje_actualizado)
    return _resolve_to_weighing_out(pesaje_actualizado)


@router.get("/{boleto}/ediciones", response_model=list[BoletoEdicionOut])
async def listar_ediciones_boleto(
    boleto: str,
    _user: Usuario = Depends(get_current_user),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> list[BoletoEdicionOut]:
    """Historial de ediciones del boleto (justificación obligatoria por edición)."""
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")
    ediciones = await _SERVICE.listar_ediciones(db, empresa, pesaje.boleto)
    return [BoletoEdicionOut.model_validate(e) for e in ediciones]


# ---------------------------------------------------------------------------
# Imágenes de BoletoPesaje
# ---------------------------------------------------------------------------


class ImagenPesajeCreate(BaseModel):
    tipo: str = Field(..., pattern="^(placa|vehiculo|documento|entrada|salida|otros)$")
    url: str


class ImagenPesajeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_imagen: uuid.UUID
    boleto: uuid.UUID
    tipo: str
    url: str


@router.get("/{boleto}/imagenes", response_model=list[ImagenPesajeOut])
async def list_imagenes(
    boleto: str,
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> list[ImagenPesajeOut]:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        return []
    result = await db.execute(
        select(ImagenPesaje).where(ImagenPesaje.boleto == pesaje.boleto)
    )
    return [
        ImagenPesajeOut.model_validate(img) for img in result.scalars().all()
    ]


@router.post("/{boleto}/imagenes", response_model=ImagenPesajeOut, status_code=201)
async def add_imagen(
    boleto: str,
    payload: ImagenPesajeCreate,
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> ImagenPesajeOut:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")

    img = ImagenPesaje(boleto=pesaje.boleto, tipo=payload.tipo, url=payload.url)
    db.add(img)
    await db.commit()
    await db.refresh(img)
    return ImagenPesajeOut.model_validate(img)


@router.post("/{boleto}/imagenes/archivo", response_model=ImagenPesajeOut, status_code=201)
async def upload_imagen(
    boleto: str,
    file: UploadFile = File(...),
    tipo: str = Form(..., pattern="^(placa|vehiculo|documento|entrada|salida|otros)$"),
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> ImagenPesajeOut:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")

    if file.content_type not in settings.allowed_image_types:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no permitido: {file.content_type}. "
            f"Permitidos: {', '.join(settings.allowed_image_types)}",
        )
    raw = await file.read()
    if len(raw) > settings.max_image_bytes:
        raise HTTPException(status_code=400, detail="El archivo supera el tamaño máximo de 10 MB")

    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    url = guardar_media_boleto(pesaje.boleto, raw, tipo=tipo, ext=ext)
    img = ImagenPesaje(boleto=pesaje.boleto, tipo=tipo, url=url)
    db.add(img)
    await marcar_fotos_placa_si_aplica(db, pesaje, tipo)

    # Update truck's photo if not set
    if tipo == "vehiculo" and pesaje.id_vehiculo:
        from sqlalchemy import select

        from app.models import Camion
        stmt = select(Camion).where(
            Camion.id_empresa == empresa.id_empresa,
            Camion.placa == pesaje.id_vehiculo
        )
        camion = (await db.execute(stmt)).scalar_one_or_none()
        if camion and not camion.foto_real_url:
            camion.foto_real_url = url

    await db.commit()
    await db.refresh(img)
    return ImagenPesajeOut.model_validate(img)


@router.delete("/{boleto}/imagenes/{id_imagen}", status_code=204)
async def delete_imagen(
    boleto: str,
    id_imagen: uuid.UUID,
    empresa: Empresa = Depends(get_current_empresa),
    db: AsyncSession = Depends(get_db),
) -> None:
    pesaje = await _buscar_pesaje(db, empresa.id_empresa, boleto)
    if pesaje is None:
        raise HTTPException(status_code=404, detail="Boleto de pesaje no encontrado")

    img_result = await db.execute(
        select(ImagenPesaje).where(
            ImagenPesaje.id_imagen == id_imagen,
            ImagenPesaje.boleto == pesaje.boleto,
        )
    )
    img = img_result.scalar_one_or_none()
    if img is None:
        raise HTTPException(status_code=404, detail="Imagen no encontrada")
    await db.delete(img)
    await db.commit()


# ---------------------------------------------------------------------------
# Peso en vivo (HAL de balanza, B7 / REQ-NF-ARQ-004)
# ---------------------------------------------------------------------------


class PesoEnVivoOut(BaseModel):
    peso_kg: float | None
    estable: bool
    conectado: bool = False
    balanza: str
    hardware: str
    timestamp: datetime


@router.get("/scale/{balanza_id}/live", response_model=PesoEnVivoOut)
async def peso_en_vivo(
    balanza_id: uuid.UUID,
    empresa: Empresa = Depends(get_current_empresa),
    current_user: Usuario = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PesoEnVivoOut:
    result = await db.execute(
        select(Balanza).where(
            Balanza.id_balanza == balanza_id,
            Balanza.id_empresa == empresa.id_empresa,
        )
    )
    balanza = result.scalar_one_or_none()
    if balanza is None:
        raise HTTPException(status_code=404, detail="Balanza no encontrada")

    try:
        # Sesión persistente: la conexión con la balanza queda emparejada y se
        # reutiliza entre polls (no se abre/cierra en cada lectura).
        sesion = await get_scale_session_manager().obtener(balanza)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    ultimo = sesion.ultimo
    return PesoEnVivoOut(
        peso_kg=sesion.peso_kg,
        estable=sesion.estable,
        conectado=sesion.conectado,
        balanza=balanza.descripcion,
        hardware=sesion.hardware,
        timestamp=ultimo.timestamp if ultimo else datetime.now(UTC),
    )