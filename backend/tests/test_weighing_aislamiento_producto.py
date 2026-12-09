"""Aislamiento multi-tenant al resolver el producto de un boleto (REG-05).

`_registrar_kardex` y `_aplicar_tolerancia` buscaban el producto solo por PK:
un boleto que apuntara al producto de otra empresa leía su `es_kardex` y su
`tolerancia`. Ahora el producto debe ser de la misma empresa que el boleto.
"""

from __future__ import annotations

import uuid
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import BoletoPesaje, Categoria, Empresa, Kardex, Producto
from app.services.weighing_service import WeighingService


async def _empresa(db: AsyncSession, nombre: str) -> Empresa:
    emp = Empresa(
        nombre_fiscal=nombre,
        rif_nit=f"J-{uuid.uuid4().hex[:10]}",
        licencia_tier="CENTRAL",
        licencia_status="ACTIVE",
        activa=True,
    )
    db.add(emp)
    await db.commit()
    await db.refresh(emp)
    return emp


async def _producto(db: AsyncSession, emp: Empresa) -> Producto:
    cat = Categoria(id_empresa=emp.id_empresa, nombre="Granos")
    db.add(cat)
    await db.flush()
    prod = Producto(
        id_empresa=emp.id_empresa,
        id_categoria=cat.id_categoria,
        nombre="Maíz",
        es_kardex=True,
        tolerancia=Decimal("1.0"),
    )
    db.add(prod)
    await db.commit()
    await db.refresh(prod)
    return prod


def _boleto(emp: Empresa, prod: Producto) -> BoletoPesaje:
    return BoletoPesaje(
        boleto=uuid.uuid4(),
        id_empresa=emp.id_empresa,
        id_producto=prod.id_producto,
        peso_neto=Decimal("1000"),
        porcentaje_desviacion=Decimal("0.05"),  # 5 % > tolerancia 1 %
    )


def _kardex_pendientes(db: AsyncSession) -> list[Kardex]:
    return [o for o in db.new if isinstance(o, Kardex)]


@pytest.mark.parametrize("misma_empresa", [True, False])
async def test_kardex_solo_con_producto_de_la_misma_empresa(
    db: AsyncSession, misma_empresa: bool
) -> None:
    a = await _empresa(db, "Empresa A")
    b = await _empresa(db, "Empresa B")
    prod = await _producto(db, a if misma_empresa else b)

    await WeighingService()._registrar_kardex(db, _boleto(a, prod))

    assert len(_kardex_pendientes(db)) == (1 if misma_empresa else 0)


@pytest.mark.parametrize("misma_empresa", [True, False])
async def test_tolerancia_solo_con_producto_de_la_misma_empresa(
    db: AsyncSession, misma_empresa: bool
) -> None:
    a = await _empresa(db, "Empresa A")
    b = await _empresa(db, "Empresa B")
    prod = await _producto(db, a if misma_empresa else b)

    advertencia = await WeighingService()._aplicar_tolerancia(db, _boleto(a, prod))

    assert (advertencia is not None) is misma_empresa
