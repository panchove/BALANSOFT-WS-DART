# BALANSOFT-WS: Documento de Diseño de Software (SDD)

**Versión:** 2.0  
**Fecha:** 2026-12-09  
**Estado:** Borrador de revisión (pendiente de cerrar los marcadores `[PENDIENTE: …]`)  
**Autor:** Documentación técnica del proyecto (revisión de `SDD.md` v1.0)  
**Norma:** ISO/IEC 25010, ISO/IEC 17025 / OIML R 76-1, ISO/IEC 27001, ISO 8601, ISO/IEC 10646 / 8859-1, ISO/IEC 18004 / 15417  
**Fuente:** `docs/SDD.md` v1.0 (única fuente de esta revisión). Fuentes declaradas por v1.0: `AGENTS.md`, `docs/*.md` vigentes, `docs/requisitos/`, `.agents/rules/`, `backend/app/`, `backend/*.sql`, `backend/migrations/`, `frontend/lib/`, `panel/`, `opencode.json`  
**Línea base del código:** `HEAD 51bb142`. Si hay conflicto, manda el código; las desviaciones de la documentación se registran en §9.2.3.

---

## Control de cambios respecto a SDD.md

| # | Cambio | Hallazgo |
|---|--------|----------|
| 1 | Se reestructura el documento según la tabla de contenido estándar (§1–§9). Las secciones de v1.0 se reubican sin perder contenido: §1 → §1/§2.1; §2 → §2.2; §3 → §3; §4 → §4; §5 → §5/§6.1; §6 → §6; §7 → §3.6 y §8.2; §11 → §1.3/§1.4/§9.1. | H-01 |
| 2 | Las secciones §8 *Calidad*, §9 *Trazabilidad* y §10 *Desviaciones* de v1.0 tenían el encabezado vacío y su contenido estaba huérfano bajo §11. Ahora tienen secciones propias: §8.2, §8.1 y §9.2.3. Se elimina el fragmento truncado del final de v1.0 (línea 638). | H-01 |
| 3 | Se eliminan los §6.2 y §6.3 duplicados de v1.0 y se conserva la versión más completa. | H-02 |
| 4 | Se corrige la sintaxis del diagrama de secuencia del pesaje: v1.0 tenía viñetas dentro de un `sequenceDiagram` y no renderiza. Las reglas de kardex pasan a notas y se separan los flujos de entrada, salida, edición y anulación. | H-03 |
| 5 | La semántica del campo `signo` de `kardex`/`conceptos_kardex` es incoherente (`+/-`, `0`, `inicial/positivo/negativo`). Se marca como `[PENDIENTE]` y se corrige la errata `bols_pesaje` → `boletos_pesaje`. | H-04 |
| 6 | Se separa el contrato del License Manager (`/token`, `/validate`, `/activate`, `/check`) del canje local de llaves de activación (`/api/v1/activacion/*`, tabla `llaves_activacion`). v1.0 los mezclaba. | H-06 |
| 7 | Se marcan como `[PENDIENTE]` las contradicciones internas en `formato_trama`, en el vínculo báscula↔indicador y en `vinculos_semaforo_balanza` (citada en flujos pero ausente del modelo de datos). | H-07 |
| 8 | Se marcan las contradicciones de roles (`18–29 módulos`, `SUPERVISOR`, valor `LOCAL` de `rol`). | H-08 |
| 9 | Se marcan las contradicciones de sincronización: verbos HTTP invertidos, *push* real vía `/weighing/create`, semántica de `pull` y la regla de conflicto «última escritura gana» frente a la idempotencia. | H-09 |
| 10 | Los conteos de tests, migraciones y claves i18n se unifican en una sola tabla con su fuente. | H-10 |
| 11 | Se marca como `[PENDIENTE]` la tabla `config_general`, que v1.0 describe a la vez como tabla de BD y como variables de entorno. | H-11 |
| 12 | Se añaden las secciones nuevas: §1.5 Visión general del documento, §2.3 Suposiciones y dependencias, §3.4 Mecanismos de interacción, §3.5 Alternativas (con marcadores), §4.3 Estructuras internas, §4.4 Flujo de datos, §5.2 Diagrama de clases, §5.3 Diagramas de estado, §7 Seguridad consolidada y §8.2 Estrategia de V&V. Todas se construyen solo con información presente en v1.0. | H-12, H-13, H-14 |
| 13 | Se corrigen erratas («Escaneia», «basicula», «interven», «Tramales», «volca», «finn», `inject.dart`, «RFC» → RIF). Se marca el permiso Android `FOREIGN_BACKGROUND`, que no es reconocible. | H-15 |
| 14 | Se separa la retención de backups GFS de la rotación de logs (v1.0 las mezclaba en la fila *Logging*). | H-16 |
| 15 | Se amplía la matriz de trazabilidad con los módulos sin cobertura (cámaras, semáforos, indicadores, conceptos de kardex, auditoría, backups). Los IDs de requisito ausentes se marcan `[PENDIENTE]`. | H-17 |
| 17 | **v2.1:** §4.2.1 se reescribe contra el DDL real; se verifican en el código la regla 10/60, la anulación, `/sync/pull`, las rutas de sync y el defecto `SUPERVISOR`. Se eliminan `config_general` y `vinculos_semaforo_balanza`, que no existen. | H-04, H-05, H-07, H-08, H-09, H-11 |
| 16 | Se unifican las rutas incoherentes de pesaje (`GET` vs `POST /scale/{id}/live`, `POST /pendientes`, `/get-by-bolete`) con marcador. | H-20 |

---

## Tabla de contenido

1. Introducción — 1.1 Propósito · 1.2 Alcance · 1.3 Referencias · 1.4 Definiciones y acrónimos · 1.5 Visión general del documento
2. Visión general del sistema — 2.1 Contexto y objetivos · 2.2 Restricciones (invariables) · 2.3 Suposiciones y dependencias
3. Arquitectura del sistema — 3.1 Modelo de alto nivel · 3.2 Contexto y descomposición · 3.3 Responsabilidades · 3.4 Interacción · 3.5 Justificación y alternativas · 3.6 Vista de despliegue
4. Diseño de datos — 4.1 Modelo lógico y físico · 4.2 Diccionario de datos · 4.3 Estructuras internas · 4.4 Flujo de datos
5. Diseño detallado de componentes — 5.1 Por módulo · 5.2 Clases y relaciones · 5.3 Secuencia y estados
6. Diseño de interfaces — 6.1 Usuario · 6.2 Externas · 6.3 Internas
7. Seguridad y control de acceso — 7.1 Autenticación y autorización · 7.2 Datos sensibles · 7.3 Consideraciones de arquitectura
8. Trazabilidad — 8.1 Matriz requisitos → diseño · 8.2 Verificación y validación
9. Apéndices y glosario — 9.1 Glosario · 9.2 Material adicional (observabilidad, CI, desviaciones)

---

## 1. Introducción

### 1.1 Propósito del documento

Este documento describe el diseño lógico, de datos, de interfaces y de despliegue de BALANSOFT-WS. Está pensado para que desarrolladores, revisores y QA implementen y verifiquen el sistema contra un único modelo. También registra dónde la documentación vigente se aparta del código en `HEAD 51bb142` (§9.2.3).

### 1.2 Alcance del sistema

BALANSOFT-WS es una **estación de pesaje industrial multi-empresa para camiones**. Funciona sin red (*offline-first*), captura el peso de básculas por serie, TCP o Bluetooth, emite boletos y tickets, lleva el inventario/kardex y se sincroniza con una central que administra cuentas, licencias y dispositivos.

**Actores**

| Actor | Responsabilidad |
|-------|-----------------|
| Operador de estación | Entrada/salida de camiones, captura de peso, impresión, captura de placa. |
| ADMIN de empresa | Catálogos, conceptos de kardex, ajustes, usuarios, llaves de activación, configuración. |
| AUDITOR | Consulta de auditoría y kardex; sin escritura. |
| Proveedor / central | Alta de cuentas, emisión de licencias, aprobación de dispositivos, panel. |
| Dispositivos | Básculas, indicadores, semáforos, cámaras, barreras e impresoras; ninguno decide sobre el boleto. |

**Dentro del alcance:** estación (Flutter + WServer), API central (`APP_ROLE=server`), panel del proveedor, HAL de dispositivos, contrato con el License Manager.

**Fuera del alcance:** los instaladores de escritorio/móvil (repo aparte `BALANSOFT-INSTALLER`), el despliegue y la compilación final (pendiente P8) y ONVIF y Modbus/MQTT (diferidos).

### 1.3 Referencias

| Documento | Uso |
|-----------|-----|
| `AGENTS.md` | Estado del proyecto, comandos y decisiones. |
| `docs/MANEJO_DB.md` | Arquitectura de BD, setup, login, licencia (§13.6) y llaves (§13.7). |
| `docs/MODELO_ESTANDAR.md` | Roles y reglas de negocio. |
| `docs/NAV.md` / `docs/INPUTS_MAP.md` | Menú, navegación y atajos. |
| `docs/OBSERVABILIDAD.md` | Métricas, alertas y diagnóstico. |
| `docs/USO-API.md` | Contrato del License Manager. |
| `docs/CONSTITUTION.md` | Reglas invariables (origen de REG-01…13). |
| `docs/requisitos/MATRIZ_TRAZABILIDAD.md`, `docs/requisitos/CONVENCIONES.md` | Requisitos y convenciones de IDs. |
| `.agents/rules/` | Reglas de dominio (seguridad de pesaje, concurrencia de I/O, paridad del ticket, ISO/IEC). |
| `specs/001-tipografia-config/` | Spec de tipografía. |
| `CHANGELOG.md` | Historial. |
| `docs/DOCUMENTACION VIEJA/` | Eliminada el 2026-12-09 (disponible en el historial de git). |
| Normas: ISO/IEC 25010, 17025 / OIML R 76-1, 27001, 8601, 10646 / 8859-1, 18004 / 15417 | Marco normativo. |

`[PENDIENTE: indicar la versión/fecha de cada documento referenciado y confirmar si existe un SRS formal distinto de docs/requisitos/.]`

### 1.4 Definiciones, acrónimos y abreviaturas

| Término | Definición |
|---------|------------|
| API | Interfaz HTTP REST de FastAPI (`/api/v1`). |
| AR-NNN | Decisión arquitectónica de este SDD (§3.5). |
| BLoC | *Business Logic Component* (patrón de estado en Flutter). |
| E2E | Prueba *end-to-end*. |
| GFS | Rotación de respaldos *Grandfather-Father-Son*. |
| HAL | *Hardware Abstraction Layer* (§9.1). |
| JWT | JSON Web Token (HS256). |
| LM / SGLB | License Manager / Servicio de Gestión de Licencias y Boletos. |
| MSSQL | Microsoft SQL Server. |
| REG-NN | Regla invariable de diseño (§2.2). |
| RIF | Registro de Información Fiscal. |
| UTC | Tiempo universal coordinado (ISO 8601). |
| V4L2 | Video4Linux2 (cámaras locales en Linux). |
| WServer | Binario PyInstaller con la API local y la BD de la estación. |

Los términos de dominio están en §9.1.

### 1.5 Visión general del documento

§2 fija el contexto, las restricciones invariables y las dependencias. §3 describe la arquitectura, las decisiones AR y el despliegue. §4 define los datos. §5 detalla los componentes y sus flujos. §6 cubre las interfaces. §7 cubre la seguridad. §8 enlaza los requisitos con el diseño y define la verificación. §9 reúne el glosario, la observabilidad, el CI y el registro de desviaciones entre la documentación y el código.

---

## 2. Visión general del sistema

### 2.1 Contexto y objetivos del diseño

**Objetivos y requisitos no funcionales que gobiernan el diseño:**

| Objetivo | Métrica / criterio |
|----------|--------------------|
| Rendimiento | p50 < 50 ms y p95 < 200 ms. |
| Metrología | Inmutabilidad del peso capturado; sobrecapacidad > 105 % rechazada. |
| Seguridad | Aislamiento multi-tenant por `id_empresa`. |
| Trazabilidad | Marcas de tiempo UTC ISO 8601; auditoría completa. |
| Internacionalización | es/en/pt. |
| Disponibilidad | Operación offline. |

### 2.2 Restricciones de diseño (invariables)

Estas reglas son fijas. Vienen de `docs/CONSTITUTION.md`, `docs/MODELO_ESTANDAR.md`, `docs/MANEJO_DB.md` y `.agents/rules/`.

| ID | Regla | Evidencia en código |
|----|-------|---------------------|
| REG-01 | Boleto `PENDIENTE → CERRADO/MODIFICADO → ANULADO`; un vehículo no puede tener dos boletos pendientes (400). | `backend/app/services/weighing_service.py:609-640` |
| REG-02 | El peso capturado de la báscula **nunca se edita**; el peso manual se marca y se audita. | `weighing_service.py`, `BoletoEdicion` |
| REG-03 | Kardex `10` = ingreso (+), `60` = despacho (−); anular un `CERRADO` genera un contra-asiento inverso; los conceptos `00/10/60` son del sistema. | `weighing_service.py:540-576, 1045-1104`; `conceptos_kardex.py` |
| REG-04 | Numeración `TA-00000001…` por empresa con `SELECT … FOR UPDATE` (en MSSQL `WITH (UPDLOCK, ROWLOCK)`); el número no se reutiliza; borrar una serie usada → 409. | `weighing_service.py:198-260` |
| REG-05 | **Toda** consulta lleva el `id_empresa` del JWT. Excepciones: el singleton `identidad_local` y las entidades de relación. | `backend/app/api/dependencies.py`, `app/models/__init__.py` |
| REG-06 | Marcas de tiempo UTC ISO 8601 en API y BD (`naive_utc` para las columnas `TIMESTAMP WITHOUT TIME ZONE`); la conversión a hora local se hace solo en Flutter. | `app/core/datetime_utils.py` |
| REG-07 | 3 roles: ADMIN / OPERADOR / AUDITOR (`TRABAJADOR` = alias); matriz de módulos con `ver/editar/ninguno`. `[PENDIENTE: número exacto de módulos — v1.0 dice «18–29» y «18» (ver H-08)]` | `app/core/seguridad_matrix.py`, `app/api/v1/endpoints/seguridad.py` |
| REG-08 | La licencia **no** limita módulos por plan; el único tope local son las sesiones (`DEMO`=3; el resto, `licencias.max_sesiones`). | `app/services/llave_activacion_service.py::limite_sesiones_por_tier` |
| REG-09 | Llave de activación `BS-XXXX-XXXX-XXXX`, SHA-256 en BD, un uso por usuario, canje con `FOR UPDATE`. | `app/services/llave_activacion_service.py:166-223` |
| REG-10 | *Offline-first*: cola local idempotente, reintento acotado y sincronización incremental. | `frontend/lib/data/datasources/local/database_helper.dart`, `backend/app/services/sync_service.py` |
| REG-11 | El layout del boleto es canónico en Flutter; el backend debe reflejar la tabla de 5 columnas de LECTURA DE PESOS. | `ticket_preview_dialog.dart`, `ticket_service.py` |
| REG-12 | Metrología: sobrecapacidad > 105 % rechazada; estabilidad obligatoria para fijar el peso; QR/Code 128 en los tickets. | `app/core/scale_parser.py`, `weighing_form_screen.dart` |
| REG-13 | Ninguna métrica ni log público expone `id_empresa`. | `app/core/monitoring.py::_normalize_path`, `tests/test_monitoring.py` |

**Restricciones tecnológicas** (según v1.0): backend FastAPI + SQLAlchemy async + Pydantic; BD PostgreSQL (SQL Server en modo degradado); frontend Flutter (Linux/Windows/Android/web); WServer PyInstaller one-file; la licencia se valida contra el LM con Ed25519.

### 2.3 Suposiciones y dependencias clave

| Tipo | Elemento | Observación |
|------|----------|-------------|
| Dependencia | PostgreSQL (local y central) | Obligatoria para la API y los tests. |
| Dependencia | Drivers ODBC + extra `sqlserver` | Solo con el motor `mssql`; sin ellos → 503. |
| Dependencia | License Manager (SGLB) | Firma Ed25519; en tests se usa un stub firmante. |
| Dependencia | `ffmpeg`, `v4l2-ctl` | Captura y descubrimiento de cámaras locales. |
| Dependencia | CUPS / spool / puerto 9100 | Impresión. `[PENDIENTE: confirmar los canales de impresión soportados]` |
| Dependencia | `ufw` + `pkexec` | Abrir el puerto de la API en la LAN. |
| Suposición | 1 máquina local = 1 empresa = 1 cuenta | Regla de `MANEJO_DB.md`. |
| Suposición | Los dispositivos no deciden sobre el boleto | AR-006. |
| Riesgo | Rate limiting no compartido entre workers (D5) | Redis pendiente. |
| Riesgo | Desviaciones entre la documentación y el código | §9.2.3 (14 puntos abiertos). |
| Riesgo | Consultas sin filtro `id_empresa` | §9.2.3 #11: corregido en la búsqueda de producto; la numeración sigue global por la UNIQUE de `numero_boleto`. |

`[PENDIENTE: suposiciones de red (latencia/ancho de banda con la central), volumen esperado por estación y política de reloj/NTP en las estaciones.]`

---

## 3. Arquitectura del sistema

### 3.1 Modelo arquitectónico de alto nivel

Cliente-servidor con estación autónoma. Una sola aplicación FastAPI cumple dos roles según `APP_ROLE` (estación `local` / central `server`), y una app Flutter funciona como cliente de la estación.

### 3.2 Diagrama de contexto y descomposición de subsistemas

```mermaid
flowchart LR
  O[Operador] --> F[App Flutter<br/>estación]
  F -->|config.json: rol + URL| W[WServer local<br/>FastAPI + BD local]
  F -->|HTTP/JWT| W
  W --> D[Básculas / indicadores<br/>semáforos / cámaras / barreras / impresoras]
  W <-->|sync push/pull| C[API central<br/>APP_ROLE=server]
  C --> CB[(BD central)]
  P[Panel del proveedor] --> C
  W --> LM[License Manager<br/>Ed25519]
  C --> LM
```

**Subsistemas**

- **Estación**: Flutter (Linux/Windows/Android/web) + un WServer PyInstaller one-file que levanta la BD local y la API en `0.0.0.0:8000`.
- **Central**: la misma app FastAPI con `APP_ROLE=server` y su propia BD; expone cuentas, licencias, dispositivos y el panel.
- **License Manager (SGLB)**: valida con firma Ed25519; hay un stub firmante para los tests E2E.
- **Panel del proveedor**: `panel/` (HTML/Bootstrap) contra la central.

**Descomposición del backend (`backend/app/`)**

| Capa | Módulos | Responsabilidad |
|------|---------|-----------------|
| Entrada | `main.py` | Selector de rol, middlewares CORS → auditoría → rate limit → métricas, `lifespan`, `/health`, `/metrics`, `/media`, manejadores de BD. |
| API | `api/v1/endpoints/` (32 módulos) | Autenticación/licencias/setup, pesajes, catálogos, inventario/kardex, reportes, dispositivos, sync, seguridad, auditoría, backups, notificaciones, entorno. |
| Dominio | `services/` (17) | `weighing_service`, `ticket_service`, `report_service`, `sync_service`, licencias/llaves, `catalog_service`, `audit_service`, `backup_service`, `semaforo_service`, vínculos. |
| Núcleo | `core/` | Configuración y motores de BD, JWT/bcrypt, auditoría, rate limit, i18n, logging, monitoring, HAL (`scale_*`, `barrera_hal`, `camara_hal`, `indicador_hal`, `semaforo_hal`). |
| Persistencia | `models/__init__.py` (35 entidades + llave), `models_server.py` (10), `schemas*.py` | SQLAlchemy async + Pydantic; separación local/central. |
| Arranque | `wserver.py`, `WServer.spec` | Asegura la BD, aplica esquema y migraciones, genera `.env` y lanza uvicorn. |

**Descomposición del frontend (`frontend/lib/`)**

| Capa | Carpetas | Responsabilidad |
|------|----------|-----------------|
| `application/` | `backup/auto_backup_service.dart` | Servicios de aplicación. |
| `core/` | config, constants, controllers, exceptions, i18n, security, services, theme, utils, widgets | `station_config`, `app_config`, `menu_config`, `typography_controller`, `wserver_manager`, i18n, HAL cliente, widgets canónicos. |
| `data/` | datasources remote/local, repositories, mappers, services | `ApiClient` (Dio), SQLite (`balansoft_ws.db` v5), `SecureStorage`, repositorios y mapeos. |
| `domain/` | entities, repositories, usecases | 12 entidades, 5 contratos de repositorio y casos de uso puros. |
| `presentation/` | providers/bloc, screens, widgets | 9 BLoCs/Cubits, pantallas por dominio, preview del ticket, monitor de báscula. |

Punto de entrada: `main.dart` (bindings, tema, DI, locales, menú, BLoCs raíz) e `injection.dart` (GetIt: datasources, repositorios y casos de uso como `lazySingleton`; BLoCs como `factory`).

### 3.3 Responsabilidades de componentes/módulos principales

| Componente | Responsabilidad | Detalle |
|------------|-----------------|---------|
| `weighing_service` | Estados del boleto, series, cálculo de netos, kardex, anulación | §5.1.1 |
| `ticket_service` | PDF/TXT/térmico con la rejilla canónica | §6.1.3 |
| `sync_service` | Cola offline y *push/pull* | §5.1.4 |
| `llave_activacion_service` | Emisión y canje de llaves, tope de sesiones | §7.1 |
| `semaforo_service` | Decisión pura de fase + vigilante | §5.1.2 |
| `scale_parser` / `scale_hal` / `scale_session` | Parseo multi-marca, transporte, sesión persistente | §5.1.2 |
| `camara_hal` | Captura IP/local | §5.1.2 |
| `monitoring` | Métricas Prometheus sin `id_empresa` | §9.2.1 |
| `wserver_manager.dart` | Ciclo de vida del WServer desde Flutter | §3.6 |
| `station_config.dart` | Lectura de `config.json` (rol + URL) | §5.1.3 |

### 3.4 Mecanismos de interacción entre componentes

| Origen → Destino | Mecanismo | Notas |
|------------------|-----------|-------|
| Flutter → WServer | HTTP REST + JWT (Dio) | Prefijo `/api/v1`; idioma por `?idioma=` / `Accept-Language`. |
| Flutter → WServer (proceso) | Arranque/parada del binario | `WServerManager` (`fuser -k 8000/tcp` al detener). |
| WServer ↔ Central | HTTP (`/sync/*`, `login-central`) | Timeout `central_timeout` (30 s) y 1 reintento ante *timeout*. |
| WServer / Central → LM | HTTP + firma Ed25519 | §6.2.1. |
| WServer → básculas/indicadores | Serie (`threading.Lock` por puerto) / TCP asíncrono | Sesión persistente `ScaleSessionManager`. |
| WServer → semáforo | HTTP REST / serie con líneas JSON | Vigilante `asyncio.Task` cada 0,5 s; solo envía diferencias. |
| WServer → cámara | HTTP snapshot / `ffmpeg` en `asyncio.to_thread` | Con timeout. |
| Prometheus → WServer | *Scrape* de `/metrics` | Solo si `METRICS_ENABLED=true`. |

### 3.5 Justificación del diseño y alternativas consideradas

| ID | Decisión | Justificación | Alternativa descartada |
|----|----------|---------------|------------------------|
| AR-001 | Una app FastAPI con dos roles (`APP_ROLE`) y dos BD. | Despliegue simple en la estación; seguridad y sync separados en la central. | Dos servicios independientes (lo dice la propia decisión). |
| AR-002 | El motor de BD se decide **solo** por el prefijo de `DATABASE_URL`. | Sin variables nuevas; SQL Server degradado (503 si falta esquema o driver). | `[PENDIENTE]` |
| AR-003 | WServer one-file que levanta la BD y la API localmente. | La estación funciona sin infraestructura. | `[PENDIENTE]` |
| AR-004 | *Offline-first* con SQLite local y cola de sync. | Operación continua sin red; idempotencia por UUID. | `[PENDIENTE]` |
| AR-005 | HAL desacoplado del parser. | Multi-marca y testeable sin hardware. | `[PENDIENTE]` |
| AR-006 | La decisión metrológica está en el backend; los actuadores no deciden. | Trazabilidad y coherencia del boleto. | `[PENDIENTE]` |
| AR-007 | Ticket canónico en Flutter, con espejo en el backend. | Paridad pantalla ↔ impresión. | `[PENDIENTE]` |
| AR-008 | Menú data-driven (`menu.json`). | Reordenar sin recompilar; `go:` legado compatible. | Menú fijo en código (implícito). |
| AR-009 | BLoC + repositorios + casos de uso. | Separación de responsabilidades; testabilidad. | `[PENDIENTE]` |
| AR-010 | Métricas agregadas sin `id_empresa`. | Observabilidad sin fuga multi-tenant. | `[PENDIENTE]` |
| AR-011 | Licencia sin *gating* por plan. | Evita degradaciones funcionales por motivos comerciales. | Planes Básico/Premium (aún citados en la documentación legada, §9.2.3 #7). |
| AR-012 | CI de 4 jobs con claves Ed25519 generadas en el runner. | No se commitean secretos; E2E con firma real. | `[PENDIENTE]` |

`[PENDIENTE: registrar para cada AR las alternativas evaluadas, los criterios y los riesgos aceptados. v1.0 solo da la justificación.]`

### 3.6 Vista de despliegue

#### 3.6.1 Estación (rol `local`)

- **WServer one-file** (`backend/wserver.py` + `WServer.spec` + `scripts/build_wserver.sh`). PyInstaller empaqueta el código FastAPI, `balansoft-ws-local.sql`, `migrations/*.sql`, `.env.plantilla` y el icono.
- **Runtime**: `~/.balansoft-ws/wserver` (o `WSERVER_HOME`). En la primera ejecución:
  1. Genera una `SECRET_KEY` aleatoria en `.env`.
  2. Asegura la BD local: crea `balansoft_ws_local` y aplica el esquema y las migraciones idempotentes. Con el motor `mssql` aplica el esquema T-SQL (Fase 2). `[PENDIENTE: v1.0 dice «34 migraciones canónicas» y «12 migraciones SQL Server»; §9.2.3 #2 dice 001–034. Confirmar el número exacto por motor.]`
  3. Levanta `uvicorn` en `0.0.0.0:8000` (LAN) o en `127.0.0.1:8000` según `API_HOST`.
  4. Abre el puerto de la API en `ufw` vía `pkexec`. El puerto 9100 es del stub del LM (opcional).
- **Configuración**: `config.json` contiene `api_base_url` y `rol` (`SERVIDOR` u `OPERADOR`). Los flags de fotos de placa están en Mantenimiento → Empresa.
- **`WServerManager`** (`frontend/lib/core/services/wserver_manager.dart`): `asegurarRunning()`, `detener()` (`fuser -k 8000/tcp`), `reiniciar()`, `estado`. Se lanza desde el login cuando el rol es `SERVIDOR`.
- **Plataformas Flutter**: `android/`, `linux/`, `windows/`, `web/`; `window_manager` (modo kiosco); `sqflite_ffi` (SQLite v5); `secure_storage` (tokens, llaves, impresora); `path_provider` (medios `fotos_placa/`).
  - Permisos Android: `ACCESS_NETWORK_STATE`, `READ_EXTERNAL_STORAGE`/`WRITE_EXTERNAL_STORAGE`. `[PENDIENTE: v1.0 cita «FOREIGN_BACKGROUND», que no es un permiso Android reconocible; confirmar el permiso real (¿FOREGROUND_SERVICE?).]`
- **Arranque de la app**:
  1. Inicializa GetIt (`injection.dart`) y `AppConfig` desde `config.json`.
  2. `HomeShell`: si `tutorialVisto = false`, muestra `WelcomeGuideDialog` (7 pasos).
  3. Si `identidad_local` está vacío, muestra `CompanySetupForm` (3 pasos). `[PENDIENTE: confirmar el contenido de los 3 pasos; v1.0 dice «nombre/fiscal/RIF, logo, configuración de báscula».]`
  4. Con empresa y licencia → `/login`.
  5. `onWindowClose` detiene el WServer solo si `esServidor` y cierra `scale_session` y `semaforo_controller`.

#### 3.6.2 Central (rol `server`)

- La misma app con `APP_ROLE=server` y la BD `balansoft_ws_server`.
- Stub del LM `lm_stub.py` en `LM_STUB_PORT` (default 9100); modos `valid`, `invalid`, `expired`, `tamper`, `unreachable`.
- Seed: `backend/scripts/seed_panel_admin.py`.
- `API_DOCS_ENABLED`: `true` en instalaciones nuevas de estación; `false` en `.env.example` de la central (expuesta a internet).

```mermaid
flowchart TB
  subgraph Estación
    APP[App Flutter] --> WS[WServer :8000]
    WS --> PG[(PostgreSQL local)]
    APP --> SQ[(SQLite v5)]
  end
  subgraph Central
    API[FastAPI server] --> PGS[(PostgreSQL central)]
    PANEL[Panel HTML] --> API
  end
  WS <--> API
  WS --> LM[LM Ed25519]
  API --> LM
```

`[PENDIENTE: puerto y host de la central en producción, TLS (pendiente P3) y topología del LM en producción.]`

---

## 4. Diseño de datos

### 4.1 Modelo de datos lógico y físico

| Almacén | Archivo / ubicación | Tablas |
|---------|---------------------|--------|
| PostgreSQL local | `backend/balansoft-ws-local.sql` + `migrations/*.sql` | 34 `CREATE TABLE` |
| PostgreSQL central | `backend/balansoft-ws-server.sql` | 10 |
| SQL Server local | `backend/sqlserver/balansoft-ws-local.sql` | 37 |
| SQLite Flutter | `database_helper.dart` (`balansoft_ws.db` v5) | 2 tablas documentadas + cola offline (ver §4.1.4) |
| LocalStorage Flutter | Preferencias | 6 claves |

Todas las tablas operativas llevan `id_empresa UUID NOT NULL` (FK a `empresas.id`).

#### 4.1.1 Modelo lógico (ER resumido)

```mermaid
erDiagram
  empresas ||--o{ usuarios : tiene
  empresas ||--o{ boletos_pesaje : emite
  empresas ||--o{ series_numeracion : define
  empresas ||--o{ conceptos_kardex : define
  series_numeracion ||--o{ boletos_pesaje : numera
  balanzas ||--o{ boletos_pesaje : pesa
  boletos_pesaje ||--o{ kardex : genera
  conceptos_kardex ||--o{ kardex : clasifica
  boletos_pesaje ||--o{ imagenes_pesaje : adjunta
  indicadores |o--o| balanzas : transmite
  balanzas |o--o{ semaforos : controla
  empresas ||--o{ camaras : registra
  empresas ||--o{ auditoria : registra
  usuarios ||--o{ password_reset_tokens : solicita
```

Este ER se deriva de las FK que v1.0 lista en §4.1. `[PENDIENTE: generar el ER completo de las 34 tablas desde balansoft-ws-local.sql; v1.0 solo detalla ~20.]`

#### 4.1.2 Esquema central

10 tablas para el rol `server`: `cuentas`, `licencias`, `credenciales`, `sesiones`, `colas_sync`, `panel_admin`, `usuarios_servidor`, `log_sistema_servidor`, `backups_servidor`, `notificaciones_servidor` (ver §4.2.2).

#### 4.1.3 Esquema T-SQL

37 tablas, espejo del esquema local con estas adaptaciones: sin `GO`; guards `IF OBJECT_ID …`; `NVARCHAR(≤255)` en las columnas indexadas (regla de 900 bytes); migraciones `.mssql.sql` idempotentes con `MERGE`/`IF NOT EXISTS`; fechas normalizadas con `naive_utc` en la aplicación. `[PENDIENTE: explicar por qué hay 37 tablas en T-SQL frente a 34 en PG; v1.0 dice que password_reset_tokens y series_numeracion «no había en PG inicial», pero ambas aparecen en §4.2.1.]`

#### 4.1.4 SQLite Flutter

| Tabla | Columnas | Propósito |
|-------|----------|-----------|
| `weighing_local` | `id`, `placa`, `peso_entrada_cam`, `peso_entrada_rem`, `peso_salida_cam`, `peso_salida_rem`, `peso_neto_cam`, `peso_neto_rem`, `peso_neto_total`, `estado`, `fecha_hora`, `uuid_offline` | Peso capturado offline, sincronizado con la BD local cuando hay red. |
| `catalog_local` | `id`, `tabla`, `clave`, `valor`, `id_empresa` | Catálogos recientes para uso offline. |

v1.0 dice que hay una «cola offline idéntica a `sync_queue` PG pero en tabla SQLite» y a la vez que existen «2 tablas locales». `[PENDIENTE: confirmar el nombre y el esquema de la tabla de cola en SQLite.]`

#### 4.1.5 LocalStorage (preferencias Flutter)

| Clave | Tipo | Valor |
|-------|------|-------|
| `printer_default` | string | Impresora térmica predeterminada. |
| `host_puerto_api` | string | `API_BASE_URL` (reflejo de `config.json`). |
| `rol` | string | `SERVIDOR` / `OPERADOR` / `LOCAL` `[PENDIENTE: «LOCAL» no figura como valor válido de config.json (§3.6.1); confirmar]` |
| `empresa_id` | UUID | Empresa activa. |
| `llave_activacion` | string | Código canjeado (opcional). `[PENDIENTE: confirmar si se guarda en LocalStorage o en secure_storage (§3.6.1); es un dato sensible.]` |
| `semaforo_config` | JSON | Última configuración usada. |

Estas claves son por usuario/dispositivo; el aislamiento multi-tenant se hace solo en la BD.

### 4.2 Diccionario de datos

#### 4.2.1 Tablas locales (PostgreSQL), verificadas contra `balansoft-ws-local.sql` + `migrations/001–034`

> **Corrección v2.1:** el diccionario de v1.0 no coincidía con el DDL real (nombres de PK y de columnas, FK de `kardex`, tablas que no existen). Esta tabla sale del DDL. `*` = PK.

| Tabla | Columnas | FK | CHECK / notas |
|-------|----------|----|---------------|
| `identidad_local` | `id*`, `id_cuenta`, `rif_nit`, `nombre_fiscal`, `nombre_comercial`, `licencia_key/tier/status/expira`, `hardware_id`, `rol_dispositivo`, `ultima_validacion`, `modo_offline` | — | Singleton, sin `id_empresa`. |
| `empresas` | `id_empresa*`, `id_cuenta`, `nombre_fiscal`, `nombre_comercial`, `rif_nit`, `direccion`, `telefono`, `email`, `logo_url`, `formato_ticket`, `formato_reporte`, `idioma`, `ruta_exportacion_reportes`, `tamano_ticket_pdf`, `fuente_ticket_pdf`, `max_ediciones_boleto`, `impresion_automatica`, `protocolo_impresion`, `impresora_nombre/host/puerto`, `fotos_placa_activas`, `fotos_placa_obligatorias`, `licencia_*`, `lm_client_id`, `lm_client_email`, `activa` | — | — |
| `usuarios` | `id_usuario*`, `id_empresa`, `id_credencial`, `nombre`, `email`, `password_hash`, `rol`, `activo`, `ultimo_login` | `empresas` | `rol IN ('ADMIN','OPERADOR','AUDITOR')` |
| `transportes` | `id_transporte*`, `id_empresa`, `codigo`, `razon_social`, `identificacion_fiscal`, `telefono`, `contacto`, `activo` | `empresas` | — |
| `marcas` | `id_marca*`, `id_empresa`, `nombre`, `logo_url` | `empresas` | — |
| `modelos_camion` | `id_modelo_camion*`, `id_empresa`, `marca_id`, `nombre`, `capacidad_carga_ton`, `foto_referencial_url`, `ejes` | `empresas`, `marcas` | — |
| `camiones` | `id*`, `id_empresa`, `placa`, `modelo_id`, `transporte_id`, `color`, `foto_real_url`, `tara_habitual`, `activo` | `empresas`, `modelos_camion`, `transportes` | — |
| `remolques` | `id_remolque*`, `id_empresa`, `placa`, `tipo_remolque`, `tara_habitual`, `foto_url`, `activo` | `empresas` | — |
| `conductores` | `cedula_dni*`, `id_empresa`, `nombre_completo`, `telefono`, `licencia_conducir`, `foto_url`, `activo` | `empresas` | — |
| `terceros` | `id_tercero*`, `id_empresa`, `codigo`, `tipo`, `razon_social`, `identificacion_fiscal`, `direccion`, `telefono`, `email`, `activo` | `empresas` | — |
| `categorias` | `id_categoria*`, `id_empresa`, `codigo`, `nombre`, `descripcion`, `activo` | `empresas` | — |
| `productos` | `id_producto*`, `id_empresa`, `id_categoria`, `codigo`, `nombre`, `descripcion`, `densidad_estandar`, `unidad_medida`, `es_kardex`, `tolerancia`, `peso_unidad`, `activo` | `empresas`, `categorias` | — |
| `almacenes` | `id_almacen*`, `id_empresa`, `codigo`, `nombre`, `ubicacion`, `capacidad_max_ton`, `stock_actual_ton`, `activo` | `empresas` | — |
| `balanzas` | `id_balanza*`, `id_empresa`, `codigo`, `descripcion`, `marca`, `modelo`, `capacidad_max`, `division`, `activo`, `is_simulada`, `puerto_com`, `ip_address`, `puerto_tcp`, `protocolo`, `formato_trama`, `baudrate`, `delimitador`, `id_indicador` | `empresas`, `indicadores` | `formato_trama IN ('auto','json','ascii')`; `delimitador` NULL o `lf/cr/crlf/stx_etx` |
| `indicadores` | `id_indicador*`, `id_empresa`, `codigo`, `descripcion`, `marca`, `modelo`, `activo`, `is_simulado`, `protocolo`, `puerto_com`, `ip_address`, `puerto_tcp`, `formato_trama`, `baudrate`, `delimitador` | `empresas` | `formato_trama IN ('auto','json','ascii')`. **No** tiene `umbral_cero_kg` ni `control_automatico` (v1.0 los copió de `semaforos`). |
| `vinculos_balanza_indicador` (mig. 034) | `id_vinculo*`, `id_empresa`, `id_bascula`, `id_indicador`, `activo` | `empresas`, `balanzas`, `indicadores` | Convive con `balanzas.id_indicador`. `[PENDIENTE: decidir cuál es la fuente de verdad del vínculo.]` |
| `semaforos` | `id_semaforo*`, `id_empresa`, `codigo`, `descripcion`, `activo`, `is_simulado`, `protocolo`, `ip_address`, `puerto_tcp`, `puerto_com`, `baudrate`, `id_balanza`, `control_automatico`, `umbral_cero_kg` | `empresas`, `balanzas` | `protocolo IN ('http','serial')` |
| `camaras` | `id_camara*`, `id_empresa`, `codigo`, `descripcion`, `marca`, `modelo`, `fabricante`, `activo`, `is_simulada`, `origen`, `url_snapshot`, `dispositivo`, `usuario`, `password`, `ubicacion` | `empresas` | `origen IN ('ip','local')`. La columna física es `password` (VARCHAR 255, **sin cifrar** en el DDL); la API expone solo `password_configurada`. |
| `barreras` | `id_barrera*`, `id_empresa`, `codigo`, `descripcion`, `activo`, `is_simulado`, `protocolo`, `ip_address`, `puerto_tcp`, `puerto_com`, `baudrate`, `ubicacion`, `control_automatico`, `tiempo_espera_segundos`, `comando_abrir`, `comando_cerrar` | `empresas` | — |
| `conceptos_inventario` | `id_concepto*` (UUID), `id_empresa`, `codigo`, `nombre`, `descripcion`, `tipo_movimiento`, `activo` | `empresas` | — |
| `conceptos_kardex` (mig. 031) | `id_concepto` (0–99), `id_empresa`, `nombre`, `descripcion`, `signo`, `es_sistema`, `activo`, `aplica_a` | `empresas` | PK `(id_empresa, id_concepto)`; `signo IN ('inicial','positivo','negativo')`; `aplica_a IN ('INGRESO','DESPACHO','AJUSTE','AMBOS')`; coherencia 0→inicial, 1–49→positivo, 50–99→negativo |
| `series_numeracion` (mig. 015) | `id_serie*`, `id_empresa`, `nombre`, `prefijo`, `inicio`, `siguiente`, `digitos`, `activa` | `empresas` | Prefijo no vacío. El contador es `siguiente` (no `ultimo_numero`). |
| `boletos_pesaje` | `boleto*` (UUID), `numero_boleto` (UNIQUE), `id_empresa`, `id_vehiculo` (placa), `remolque`, `id_remolque`, `id_transporte`, `id_conductor`, `id_producto`, `id_almacen`, `id_balanza`, `tipo_tercero`, `id_tercero`, `multi_despacho_recepcion` (inerte), `fecha_hora_entrada`, `peso_entrada_vehiculo`, `peso_entrada_remolque`, `foto_entrada_url`, `fecha_hora_salida`, `peso_salida_vehiculo`, `peso_salida_remolque`, `foto_salida_url`, `fotos_placa_tomadas`, `documento`, `guia_sunagro`, `medida`, `flete`, `costo_flete`, `observaciones`, `creado_por`, `salida_por`, `modificado_por`, `anulado_por`, `motivo_anulacion`, `ediciones_count`, `motivo_modificacion_ultima`, `ultimo_editor_nombre`, `max_ediciones_boleto_aplicado`, `peso_total_entrada`, `peso_total_salida`, `peso_neto`, `peso_neto_declarado`, `peso_diferencia`, `porcentaje_desviacion`, `peso_bruto`, `peso_tara`, `diferencia_peso`, `porcentaje_diferencia`, `densidad`, `litros`, `unidades`, `estado_boleto`, `es_peso_manual`, `sincronizado`, `sync_intentos` | `empresas`, `remolques`, `transportes`, `conductores`, `productos`, `almacenes`, `balanzas`, `terceros` | `peso_entrada_vehiculo >= 0`. En el DDL canónico no hay `id_serie`. `[PENDIENTE: confirmar si la migración 015 añade id_serie y si hay CHECK de estado_boleto.]` |
| `boletos_ediciones` | `id_edicion*`, `id_empresa`, `boleto`, `numero_boleto`, `id_usuario`, `usuario_nombre`, `rol_usuario`, `fecha_edicion`, `ip`, `justificacion`, `estado_anterior`, `estado_nuevo`, `campos_modificados`, `edicion_numero`, `sync_operation_id` | `empresas`, `boletos_pesaje`, `usuarios` | `edicion_numero >= 1`; justificación no vacía; transición de estados válida |
| `imagenes_pesaje` | `id_imagen*`, `boleto`, `tipo`, `url` | `boletos_pesaje` | Sin `id_empresa`: se aísla a través del boleto. |
| `kardex` | `id_kardex*`, `id_empresa`, `id_movimiento`, `fecha_kardex`, `id_producto`, `id_almacen`, `fecha_documento`, `documento`, `id_concepto`, `valor`, `boleto` | `empresas`, `productos`, `almacenes`, **`conceptos_inventario`** (UUID), `boletos_pesaje` | Sin columna `signo`: el sentido lo da `id_movimiento`. La relación con `conceptos_kardex` es lógica (`id_movimiento` = `id_concepto`), no una FK. |
| `sync_queue` | `id_sync*`, `id_empresa`, `entidad`, `operacion`, `entidad_id`, `payload` (JSONB), `pendiente`, `intentos`, `error` | `empresas` | — |
| `sync_logs` | `id_log*`, `id_empresa`, `tipo`, `entidad`, `registros`, `errores`, `detalle` | — | — |
| `auditoria` | `id_auditoria*`, `id_usuario`, `id_empresa`, `accion`, `entidad`, `entidad_id`, `detalle`, `ip` | `usuarios` | Guarda `id_usuario`, no `email_usuario` como decía v1.0. |
| `logs_sistema` | `id_log*`, `nivel`, `modulo`, `mensaje`, `detalle` | — | — |
| `configuraciones` | `clave*`, `valor`, `descripcion`, `id_empresa` | `empresas` | Clave-valor. |
| `parametros_sistema` | `parametro*`, `valor`, `grupo`, `descripcion` | — | Global. |
| `permisos_acceso` (mig. 012) | `id_empresa`, `rol`, `modulo`, `acceso` | `empresas` | PK `(id_empresa, rol, modulo)` |
| `recordatorios` | `id*`, `id_empresa`, `id_usuario`, `titulo`, `mensaje`, `programada_para`, `recurrencia`, `activo`, `ultima_ejecucion` | `empresas`, `usuarios` | — |
| `notificaciones` | `id*`, `id_empresa`, `tipo`, `severidad`, `titulo`, `mensaje`, `acciones`, `estado`, `origen`, `id_recordatorio`, `id_referencia`, `dedup_key`, `programada_para`, `entregada_os_en`, `leida_en`, `expira_en` | `empresas`, `recordatorios` | UNIQUE `(id_empresa, dedup_key)` |
| `llaves_activacion` (mig. 025) | `id*`, `id_empresa`, `id_usuario`, `codigo_hash`, `codigo_preview`, `estado`, `expira_en`, `consumida_en`, `consumida_por_hw`, `ip_consumo`, `user_agent`, `creado_por` | `empresas`, `usuarios` | `estado IN ('activa','consumida','revocada')` |
| `password_reset_tokens` | `id*`, `id_usuario`, `token_hash`, `expira`, `usado` | `usuarios` | — |

**No existen en el esquema** (v1.0 las describía como tablas): `config_general` (los flags son variables de `.env` que lee `config.py`), `vinculos_semaforo_balanza` (el vínculo es `semaforos.id_balanza`), `flota` y `catálogos` (eran agrupaciones, no tablas). Entre el canónico y las migraciones hay **37** tablas distintas. `[PENDIENTE: conciliar con las «34 tablas» que declara v1.0.]`

#### 4.2.2 Tablas centrales

| Tabla | Propósito |
|-------|-----------|
| `cuentas` | Cuenta titular; `rol` (`SERVIDOR`/`OPERADOR`), `api_base_url`, `licencia_verificada`. |
| `licencias` | `estado` (`AVAILABLE`/`IN_INVENTORY`/`EXPIRED`/`HARDWARE_MISMATCH`), `product_code=WS`, `fecha_expiracion`, `nonce`, `server_time`, `max_sesiones`. |
| `credenciales` | Dispositivos registrados; FK a `cuenta.id`, `hardware_id`, token. |
| `sesiones` | Sesión activa por dispositivo. |
| `colas_sync` | Análogo central de `sync_queue`; *upsert* por UUID. |
| `panel_admin` | Configuración del panel del proveedor. |
| `usuarios_servidor` | Usuarios del servidor. |
| `log_sistema_servidor` | Eventos del servidor. |
| `backups_servidor` | Snapshots de la BD central. |
| `notificaciones_servidor` | Notificaciones al panel. |

`[PENDIENTE: el rol del dispositivo (SERVIDOR_LOCAL/LOCAL, servidor.dispositivos.rol) no tiene tabla dispositivos en esta lista; confirmar dónde se guarda.]`

#### 4.2.3 Enumeraciones y rangos

| Entidad | Valores / rango | Observación |
|---------|-----------------|-------------|
| `usuarios.rol` | `ADMIN`, `OPERADOR`, `AUDITOR` (`TRABAJADOR` = alias) | CHECK en BD. **Corregido (2026-12-09):** `pesajes.py` y `dependencies.py` ya no usan el rol inexistente `SUPERVISOR`; peso manual, anulación y edición de catálogos quedan solo para ADMIN (`tests/test_permisos_pesaje.py`). |
| `boletos_pesaje.estado_boleto` | `PENDIENTE`, `CERRADO`, `MODIFICADO`, `ANULADO` | Diagrama en §5.3.2. |
| `kardex.id_movimiento` | 0 = saldo inicial; 1–49 positivos (10 = ingreso por báscula); 50–99 negativos (60 = despacho por báscula) | Coherencia con `conceptos_kardex`. |
| `conceptos_kardex.signo` | `inicial`, `positivo`, `negativo` | CHECK `chk_ck_signo` (resuelve H-04). |
| `conceptos_kardex.es_sistema` | `true` (0/10/60), `false` | — |
| `formato_trama` (balanzas/indicadores) | `auto`, `json`, `ascii` | CHECK en BD. La marca (Toledo, Rice Lake, MT-SICS, Yaohua, Torrey, Keli) la detecta `scale_parser`; **no** es un valor de columna. |
| Delimitador serie | `lf` (`\n`), `cr` (`\r`), `crlf` (`\r\n`), `stx_etx` (`\x02` … `\x03`) | — |
| Protocolo de báscula/indicador | `tcp`, `serial` | Elige `TcpScaleHAL` / `SerialScaleHAL`. |
| Protocolo de semáforo | `http`, `serial` | — |
| Origen de cámara | `ip`, `local` | — |
| Ubicación de cámara | `entrada`, `salida`, `ambos` | — |
| Fase del semáforo | `SIN_BALANZA`, `SALIDA`, `AUTORIZADO`, `ESPERANDO`, `INESTABLE`, `PESANDO` | Diagrama en §5.3.3. |
| Sufijo de foto de placa | `placa_trasera`, `frente`, `placa_remolque` | En `POST /camaras/{id}/capturar`. |
| Motor de BD | `postgres`, `mssql` | `db_engine.py`. |
| `central_timeout` | 1–600 (default 30 s) | `config.py`. |
| `central_max_intentos` | ≥ 1 (default 2) | Un solo reintento ante *timeout*. |
| Estado de licencia (LM) | `AVAILABLE`, `IN_INVENTORY`, `EXPIRED`, `HARDWARE_MISMATCH` | — |

#### 4.2.4 Índices

| Tabla | Índice | Propósito |
|-------|--------|-----------|
| `boletos_pesaje` | `idx_boles_empresa_estado` (`id_empresa`, `estado`) | Listado y pendientes. |
| `kardex` | `idx_kardex_empresa_mov` (`id_empresa`, `id_movimiento`) | Saldos. |
| `series_numeracion` | `uq_series_empresa_numero` (`id_empresa`, `ultimo_numero`, `prefijo`) | Evitar solapes. `[PENDIENTE: un UNIQUE que incluye ultimo_numero, un contador mutable, no garantiza unicidad de serie; confirmar la definición.]` |
| `empresas` | `empresas_nombre_idx` (`nombre_fiscal`) | Búsqueda por razón social. |
| `balanzas` | `idx_balanza_indicador` (`id_empresa`, `id_indicador`) | Join con indicadores. |
| `semaforos` | `idx_semaforo_balanza` (`id_empresa`, `id_balanza`) | Vigilante. |
| `camaras` | `idx_camara_empresa_origen` (`id_empresa`, `origen`) | Descubrimiento. |
| `auditoria` | `idx_auditoria_entidad_fecha` (`entidad`, `entidad_id`, `created_at DESC`) | Volcados. `[PENDIENTE: no empieza por id_empresa; revisar contra REG-05.]` |
| `sync_queue` | `uq_sync_uuid` (`uuid`, `fallido`) | Idempotencia. `[PENDIENTE: un UNIQUE sobre (uuid, fallido) permite dos filas con el mismo uuid; confirmar.]` |
| `conceptos_kardex` | `uq_concepto_empresa` (`id_empresa`, `id_concepto`) | Clave compuesta. |
| `imagenes_pesaje` | `idx_imagen_boleto` (`boleto_id`, `tipo`) | Media por boleto. |

### 4.3 Estructuras de datos internas

| Estructura | Módulo | Contenido / uso |
|------------|--------|-----------------|
| `(peso, status, motivo)` | `scale_parser.parse_weight_frame` | Resultado del parseo de una trama; `None` si es ambigua. |
| `ScaleSessionManager` | `scale_session.py` | Sesión persistente por báscula: configuración (`formato_trama`, `baudrate`, `delimitador`, `capacidad_max`) y estabilidad (`_es_estable`: peso repetido en N muestras). Se recrea al cambiar la configuración. `[PENDIENTE: valor de N.]` |
| `ContextoSemaforo` | `semaforo_service.py` | Entrada de `decidir_semaforo`: lectura de la báscula, estabilidad, umbral y estado del último boleto. |
| `DecisionSemaforo(fase, Luces)` | `semaforo_service.py` | Salida de la decisión. |
| `Luces` (+ `diferencias`) | `semaforo_service.py` | Estado de las luces y del zumbador; diferencia contra el último estado enviado. |
| Registro de `sync_queue` | `sync_service.py` / SQLite | `uuid`, `tabla`, `operacion`, `registro_json`, `intentos_sync`, `fallido`. |
| Fila de la tabla de pesos | `ticket_service._filas_lectura_pesos` | Celdas `(texto, tipo)` con `hdr`/`lab`/`val`/`val_bold`. |
| Nodo de menú | `menu.json` | `{clave, icono, label, modulo, accion?}`; el índice se deriva al cargar. |

### 4.4 Flujo de datos entre componentes

```mermaid
flowchart LR
  B[Báscula / indicador] -->|trama| HAL[scale_hal + scale_parser]
  HAL --> SS[ScaleSessionManager]
  SS -->|peso + estabilidad| API[API pesajes]
  SS --> SEM[Vigilante semáforo]
  API --> BOL[(boletos_pesaje)]
  API --> KAR[(kardex)]
  API --> AUD[(auditoria)]
  CAM[Cámara IP/local] -->|JPEG| API
  API --> IMG[(imagenes_pesaje)]
  F[Flutter] <-->|REST/JWT| API
  F --> SQL[(SQLite offline)]
  SQL -->|cola| API
  API <-->|push/pull| C[Central]
  BOL --> TK[ticket_service PDF/TXT]
```

---

## 5. Diseño detallado de componentes

### 5.1 Diseño por módulo

#### 5.1.1 Pesaje (`weighing_service`, `pesajes.py`)

- **Entrada**: control anti-duplicado (boleto `PENDIENTE` de la misma placa en la empresa → 400), número de serie con bloqueo, alta del boleto `PENDIENTE` con el peso de entrada. `es_manual=False` si el peso viene del hardware.
- **Salida**: valida que el boleto esté `PENDIENTE` y sea de la empresa; registra el peso de salida, calcula los netos, inserta el movimiento de kardex (10 o 60), pasa a `CERRADO` con `fecha_hora_salida` en UTC y fija `fotos_placa_tomadas` si corresponde.
- **Edición**: un boleto `CERRADO` pasa a `MODIFICADO` con `ediciones_count += 1` y un registro `BoletoEdicion` con motivo obligatorio. El peso capturado no se edita (REG-02).
- **Anulación**: con motivo obligatorio; contra-asiento inverso en kardex; estado `ANULADO`; libera la placa.
- **Datos adicionales**: `documento`, `guia_sunagro`, `medida`, `flete`, `costo_flete`, `densidad`, `litros`, `unidades` no se muestran ni se guardan en la ENTRADA; se capturan al cargar la SALIDA.
- **Listado**: `_enriquecer_pesajes_lista` hace 7 consultas por página como máximo, todas filtradas por `id_empresa`.

- **Regla 10/60 (verificada, `weighing_service.py:526-529`):** `es_ingreso = peso_neto >= 0` → `KARDEX_INGRESO` (10); si no → `KARDEX_DESPACHO` (60).
- **Anulación (verificada, `weighing_service.py:1056-1072`):** se anula en cualquier estado salvo `ANULADO` (400). Si era `PENDIENTE` libera el vehículo; el kardex se cancela con su inverso (10↔60) sin borrar la historia.

`[PENDIENTE: dónde se aplica la tolerancia del 105 %.]`

#### 5.1.2 Dispositivos

**Básculas**
- Descubrimiento: `GET /balanzas/descubrir?incluir_simuladas=true` (default `true`). Escanea puertos serie (`/dev/ttyACM*`, globs) y red TCP (`127.0.0.1:9100`, rango configurable). Devuelve `id`, `marca` inferida, `formato_trama`, `baudrate`, `delimitador`, `is_simulada`.
- Alta manual: `POST /balanzas` (`BalanzaCreate`). Si `is_simulada`, no requiere hardware.
- Parser: Toledo/Rice Lake/Yaohua/Torrey/Keli en ASCII `ST,GS,+NNNN.NNkg`, con STX/ETX y checksum XOR opcional; MT-SICS `S S NNN.NN kg`.
- Lectura en vivo: `GET /weighing/scale/{id}/live` (sesión persistente; `status` estable/inestable).
- Prueba: `POST /balanzas/{id}/probar`; si no llegan datos en 1–2 s, se reporta sin báscula.

**Indicadores**
- Entidad propia con marca, modelo, protocolo y canal. Enlace 1:1 con la báscula: `POST /indicadores/{id}/balanzas/{id_balanza}/enlazar`. Borrar un indicador enlazado → 409.
- Prueba: `POST /indicadores/{id}/probar`.
- `[PENDIENTE: v1.0 cita «POST /.../desenlazar»; confirmar la ruta real para desenlazar.]`
- `[PENDIENTE: v1.0 dice que decidir_semaforo usa el peso del indicador, pero el semáforo se vincula a la balanza (id_balanza); confirmar la fuente de la lectura.]`

**Semáforos**
- Canales: HTTP/REST `http://{ip}:{puerto}/api/semaforo` (`HttpSemaforoHAL`) y serie `/dev/bsdd_semaforo_acm` (`SerialSemaforoHAL`, líneas JSON + `\n`, `threading.Lock` por ruta dentro de `asyncio.to_thread`).
- Vigilante: un `asyncio.Task` por semáforo, cada 0,5 s. Envía solo los cambios; si un envío falla, reintenta sin actualizar su memoria.
- `decidir_semaforo` (función pura), por orden de precedencia: `SIN_BALANZA` (rojo) → `SALIDA` (verde) → `AUTORIZADO` (verde) → `ESPERANDO` (rojo) → `INESTABLE` (rojo + amarillo `flash`) → `PESANDO` (rojo).
- `GET /semaforos/{id}/estado` devuelve la fase, las luces y el peso/boleto que motivó la decisión.

**Cámaras**
- IP: `url_snapshot`; `probar` descarga sin guardar; `snapshot` hace de proxy del frame; `capturar` guarda el JPEG como media `tipo='placa'` con sufijo, fija `fotos_placa_tomadas` y audita `CAPTURA`.
- Local: `dispositivo` V4L2; `CamaraLocalHAL` captura **un** frame con `ffmpeg -frames:v 1` en `asyncio.to_thread` con timeout.
- Descubrimiento: `GET /camaras/descubrir?incluir_locales&incluir_registradas` (deduplicado por equipo físico).
- `_validar_config` valida según `origen` y no mezcla URL y dispositivo.
- Regla de placa: se pide una sola vez por boleto. Si `fotos_placa_obligatorias` y el boleto no tiene foto → se bloquea el guardado (422).
- Las fotos **no** aparecen en el ticket/PDF/TXT.

**Barreras**
- Entidad propia: CRUD, `POST /barreras/{id}/probar`, `GET /barreras/{id}/estado`. No intervienen en el ciclo del boleto.

**Vínculos**
- `POST/GET /vinculos`, `POST /vinculos/{id}/activar`, `DELETE /vinculos/{id}`; todas las consultas filtran por `id_empresa`.

#### 5.1.3 Arranque y sesión

1. Flutter (`station_config.dart`) lee `config.json` (`api_base_url`, `rol`).
   - `SERVIDOR`: levanta el WServer propio; el primer login del ADMIN aplica el borrador de empresa y deja `SERVIDOR_LOCAL` en `identidad_local`.
   - `OPERADOR`: sin BD propia; apunta a la API del titular y necesita una llave de activación válida (`POST /api/v1/activacion/validar`). `[PENDIENTE: v1.0 sitúa el canje «al login»; según AGENTS.md lo exige el instalador (paso 1c). Confirmar.]`
   - `LOCAL`: `[PENDIENTE: v1.0 lo describe como «secundario, sin exigencia de llave nueva» y a la vez lo mezcla con el alias TRABAJADOR; definir si es un rol de estación válido.]`
2. Login: `POST /api/v1/auth/login` (JWT HS256 con `sub` = email y `jti`); `POST /api/v1/auth/login-central` (timeout configurable, un solo reintento ante `ConnectTimeout`/`ReadTimeout`; `ConnectError`/DNS/401/400/403 → una sola llamada); `POST /api/v1/auth/login-local` (offline). `[PENDIENTE: «si falla, opera en modo readonly» — definir qué funciones quedan en ese modo.]`
3. Licencia: `GET /api/v1/license` → `{tier, max_sesiones, id_empresa, rol}`, sin *gating* por plan.
4. Identidad: `/api/v1/identity` fija `SERVIDOR_LOCAL`/`LOCAL` en `identidad_local`. `[PENDIENTE: v1.0 asigna el efecto de escritura a GET; confirmar el verbo (§6.3 lista GET y POST).]`

#### 5.1.4 Sincronización

1. **Encolado**: `sync_queue` guarda `entidad`, `operacion`, `entidad_id`, `payload` (JSONB), `pendiente`, `intentos` y `error`. En el boleto, `sincronizado` y `sync_intentos` marcan el estado.
2. **Push**: lee `fallido = false AND intentos_sync < 3` y lo envía a la central; la central hace *upsert* por UUID.
3. **Pull (verificado, `sync.py:72-92`)**: `GET /sync/pull` devuelve hasta 500 boletos ya sincronizados (`sincronizado = true`) de la empresa, para reconstruir la caché local. No devuelve registros fallidos (como decía v1.0) ni catálogos (van por `/catalogs/sync`).
4. **Idempotencia**: un segundo *push* con el mismo UUID se ignora.
5. **Conflictos**: tras 3 fallos se marca `fallido = true` y se notifica. `[PENDIENTE: v1.0 dice a la vez «última escritura gana»; definir si hay LWW o solo idempotencia.]`
6. `[PENDIENTE: §9.2.3 #6 — en Dart el push real usa /weighing/create y las constantes syncPush/syncPull no tienen uso; el diseño debe reflejar el mecanismo real.]`

Fechas: UTC en BD y API (`naive_utc()` quita `tzinfo`); conversión local en Flutter (`DateFormat('dd/MM/yyyy – HH:mm')`).

#### 5.1.5 Ticket (`ticket_service`)

Ver §6.1.3.

### 5.2 Diagramas de clases y relaciones

```mermaid
classDiagram
  class ScaleHAL
  class TcpScaleHAL
  class SerialScaleHAL
  ScaleHAL <|-- TcpScaleHAL
  ScaleHAL <|-- SerialScaleHAL
  class ScaleSessionManager {
    +obtener(balanza)
    -_es_estable()
  }
  ScaleSessionManager --> ScaleHAL
  ScaleHAL ..> scale_parser : parse_weight_frame

  class SemaforoHAL
  class HttpSemaforoHAL
  class SerialSemaforoHAL
  SemaforoHAL <|-- HttpSemaforoHAL
  SemaforoHAL <|-- SerialSemaforoHAL
  class SemaforoController {
    +asegurar_activos()
    +detener_todas()
    +enviar_manual()
  }
  SemaforoController --> SemaforoHAL
  SemaforoController --> ScaleSessionManager
  SemaforoController ..> decidir_semaforo

  class CamaraHAL
  class CamaraLocalHAL
  get_camara_hal ..> CamaraHAL
  get_camara_hal ..> CamaraLocalHAL
```

Las clases base `ScaleHAL` y `SemaforoHAL` son abstracciones implícitas en v1.0. `[PENDIENTE: confirmar los nombres reales de las clases base/protocolos y diagramar las capas de servicio (weighing_service, sync_service) y los BLoCs de Flutter.]`

### 5.3 Diagramas de secuencia y estados

#### 5.3.1 Secuencia del ciclo de pesaje

```mermaid
sequenceDiagram
  participant U as Operador
  participant F as Flutter
  participant W as WServer
  participant S as Báscula
  participant C as Central

  Note over U,C: ENTRADA
  U->>F: Nuevo pesaje (placa)
  F->>W: GET /weighing/scale/{id}/live
  W->>S: Lee trama (sesión persistente)
  S-->>W: Peso + estado
  W-->>F: Peso estable
  F->>W: POST /weighing/create
  W->>W: Anti-duplicado (placa PENDIENTE, id_empresa) → 400 si existe
  W->>W: Serie FOR UPDATE → TA-NNNNNNNN
  W->>W: Inserta boleto PENDIENTE (peso inmutable, es_manual)
  W-->>F: Boleto PENDIENTE + número
  W-)C: Sync push (UUID) [opcional]

  Note over U,C: SALIDA
  U->>F: Registrar salida
  F->>W: POST /weighing/close
  W->>W: Valida PENDIENTE + id_empresa
  W->>W: Calcula netos
  W->>W: Kardex: peso_neto ≥ 0 → 10, si no → 60
  W->>W: CERRADO, fecha_hora_salida = UTC
  W-->>F: Boleto CERRADO + ticket

  Note over U,C: ANULACIÓN
  U->>F: Anular (motivo)
  F->>W: POST /weighing/anular
  W->>W: Valida estado ≠ ANULADO
  W->>W: Contra-asiento inverso (10↔60)
  W->>W: ANULADO + auditoría
  W-->>F: Boleto ANULADO
```

En v1.0, la ENTRADA insertaba el boleto «con peso capturado» **antes** de leer la báscula. Aquí se ordena la lectura antes del alta. `[PENDIENTE: confirmar el orden real en el código y si /weighing/create recibe el peso desde Flutter o lo lee el backend.]`

#### 5.3.2 Estados del boleto

```mermaid
stateDiagram-v2
  [*] --> PENDIENTE: entrada
  PENDIENTE --> CERRADO: salida
  CERRADO --> MODIFICADO: edición con motivo
  MODIFICADO --> MODIFICADO: nueva edición
  PENDIENTE --> ANULADO: anulación (libera vehículo)
  CERRADO --> ANULADO: anulación + contra-asiento
  MODIFICADO --> ANULADO: anulación + contra-asiento
  ANULADO --> [*]
```

Verificado: un `PENDIENTE` se puede anular (`weighing_service.py:1056`).

#### 5.3.3 Fases del semáforo

```mermaid
stateDiagram-v2
  [*] --> SIN_BALANZA
  SIN_BALANZA --> AUTORIZADO: lectura ≤ umbral, sin pendiente
  AUTORIZADO --> INESTABLE: peso > umbral, inestable
  INESTABLE --> PESANDO: estable
  PESANDO --> ESPERANDO: peso ≤ umbral con boleto PENDIENTE
  ESPERANDO --> SALIDA: boleto CERRADO con salida
  SALIDA --> AUTORIZADO: siguiente ciclo
  AUTORIZADO --> SIN_BALANZA: sin lectura
```

La fase sale de una función pura evaluada cada 0,5 s con la precedencia de §5.1.2. Las transiciones del diagrama son ilustrativas, no un autómata explícito.

---

## 6. Diseño de interfaces

### 6.1 Interfaces de usuario

#### 6.1.1 Navegación

- Menú data-driven `menu.json`: `clave` → índice de `HomeShell._pages` (`AccesosDefault.indiceDe`). El JSON **no** serializa `index`; las acciones `go:*` legadas se resuelven con `ejecutarAccion()`.
- Dispositivos: v1.0 indica pantallas independientes (Básculas, Indicadores, Semáforos, Cámaras, Impresoras) y a la vez registra en §9.2.3 #3 que `dispositivos_screen.dart` con pestañas sigue existiendo. `[PENDIENTE: confirmar la estructura de pantallas y la tabla de índices definitiva.]`
- Atajos: `docs/INPUTS_MAP.md`. `[PENDIENTE: colisión Alt+I (inventario vs ingresos), §9.2.3 #13.]`

#### 6.1.2 Pantallas principales

| Pantalla | Función |
|----------|---------|
| Login | Autenticación; asegura el WServer cuando el rol es `SERVIDOR`. |
| `WelcomeGuideDialog` | Tutorial de 7 pasos, una sola vez. |
| `CompanySetupForm` | Alta de empresa en 3 pasos. |
| Formulario de pesaje | Entrada/salida, captura de peso, bloque de foto de placa. |
| Preview de ticket | Fuente de verdad del layout. |
| Dispositivos | CRUD, detección, prueba. |
| Auditoría | Pestañas Transaccional / Registro. |
| Conceptos de kardex, Ajustes de inventario | Catálogo y ajustes manuales. |

`[PENDIENTE: wireframes o capturas, y criterios de accesibilidad (contraste AA, tipografía spec 001).]`

#### 6.1.3 Ticket (layout canónico)

El preview de Flutter (`ticket_preview_dialog.dart`) es la fuente de verdad. La tabla LECTURA DE PESOS es igual en el rollo térmico de 80/58 mm, en la hoja (media carta/Carta/A4) y en el TXT.

| Col. | Contenido |
|------|-----------|
| 1 (etiqueta) | `ENTRADA:`, `SALIDA:`, `TOTALES:`, `PESO NETO:` |
| 2 (Fec, Hrs) | `dd/mm/aaaa – HH:MM` (U+2013); en `PESO NETO:`, el valor numérico. |
| 3 (CAMIÓN) | kg de camión; `TOTALES:` = neto del camión; `PESO NETO:` = sufijo `(INGRESO)`/`(DESPACHO)`. |
| 4 (REMOLQUE) | kg de remolque (si `tiene_remolque`); `TOTALES:` = neto del remolque. |
| 5 (TOTAL) | kg totales; `TOTALES:` = neto total. |

`[PENDIENTE: v1.0 dice en la columna 4 que «TOTALES: vacío» y en la 5 que «TOTALES = netos por vehículo (camión+remolque+total)»; confirmar que la fila TOTALES lleva el neto del remolque en la columna 4.]`

- Rollo térmico: `_tamano_tabla_pesos()` usa un tamaño único (80 mm ≈ 6,3 pt; 58 mm ≈ 4,5 pt; por debajo de 4,5 pt corta por carácter); `_REQUIERE_TABLA_PESOS`/`_RATIOS_TABLA_PESOS`; pesos con formato `'12.345,67 kg'` o vacío.
- Hoja: mismos ratios, tamaño ajustado al ancho; `_DS_TAM_ETIQ_FILA = ts − 2.5`, `_DS_TAM_VALOR_FILA = ts − 0.5`, `_PADDING_FILA_HOJA = 1.0`.
- TXT: anchos `(13, 20, 14, 14, 14)`; línea de guiones antes de `PESO NETO:`.
- Aparecen: la marca de agua `ANULADO` (`#C53030`) y la fila `SALIDA:` solo si hay salida.
- No aparecen: los datos adicionales en la ENTRADA ni las fotos de placa.
- Deuda D7: título del ticket incoherente entre el backend y el preview.

### 6.2 Interfaces externas

#### 6.2.1 License Manager (`docs/USO-API.md`)

| Método | Ruta | Propósito | Entrada | Respuesta | Códigos |
|--------|------|-----------|---------|-----------|---------|
| POST | `/token` | Token de acceso | `username`, `password` | `access_token` + `refresh_token` | 200, 401 |
| POST | `/validate` | Validar licencia | `license_key` | `{valid, motivo}` firmado | 200 |
| POST | `/activate` | Activar licencia en el LM | `license_key` `[PENDIENTE: v1.0 da también codigo BS-… en otra tabla]` | `[PENDIENTE]` | 200, 400 |
| GET | `/{license_key}/check` | Estado | — | `{estado, product_code, expires_at, …}` | 200 |

- **Campos firmados (Ed25519)**: `licensee_id`, `licensee_name`, `product_code` (`WS`), `license_version`, `issuer_name`, `issue_date`, `license_key`, `nonce` + `signature`. `[PENDIENTE: v1.0 dice «firma sobre los 7 campos anteriores + nonce» y también «9 campos»; fijar la lista canónica.]`
- **Anti-replay**: `nonce` + `server_time` dentro de [−5 min, +24 h] respecto al cliente.
- Estados: `AVAILABLE`, `IN_INVENTORY`, `EXPIRED`, `HARDWARE_MISMATCH`.

> **Separación corregida (H-06):** el canje de una **llave de activación de estación** (`BS-XXXX-XXXX-XXXX`, tabla `llaves_activacion`, `FOR UPDATE`, aviso con `dedup_key = llave_activacion:{id}`) es un endpoint **de la API local** (`POST /api/v1/activacion/validar`), no del LM. v1.0 lo describía dentro de `/activate` del LM y usaba `dedup_key = llave_activacion:{id_empresa}`, valor incoherente con su §4.1.

#### 6.2.2 Hardware

- **Tramas de báscula**: Toledo/GSI `ST,GS,+NNNN.NNkg`; Rice Lake/iQ `01+NNNN.NN`; MT-SICS `S S NNN.NN kg`; Yaohua `=+NNNN.Nkg`; Torrey LQ; Keli `ST,GS,+NNNN.N`. Delimitadores `lf|cr|crlf|stx_etx`, checksum XOR opcional.
- **Semáforo (JSON)**: `{"color":"rojo|amarillo|verde","action":"on|off|flash"}`, `{"zumbador":"on|off"}`, `{"all":"off"}`, `{"reset":true}`, alias `luz`, atajos `{"rojo":true}` / `{"verde":"flash"}`.
- **Cámara**: HTTP GET del snapshot (auth básica opcional; MIME JPEG/PNG/WEBP; tamaño máximo) o `ffmpeg` sobre V4L2/DirectShow/AVFoundation.

#### 6.2.3 Central (vista desde la estación)

`login-central`, `/sync/*`. Ver §6.3.1, grupo Central.

### 6.3 Interfaces internas

#### 6.3.1 API REST (`/api/v1`)

Los módulos registran sus rutas en `API_ROUTERS` (local) o `SERVER_ROUTERS` (central); el prefijo `/api/v1` se añade al nivel del router.

| Grupo | Módulos | Rutas |
|-------|---------|-------|
| Auth / sesión | `auth.py`, `identity.py`, `setup.py`, `usuarios.py` | `POST /register`, `POST /login`, `POST /login-central`, `POST /refresh-token`, `GET /license`, `POST /logout`, `POST /setup/estado`, `GET|POST /identity`, `POST /forgot-password`, `POST /reset-password` |
| Pesaje | `pesajes.py` | `POST /create`, `POST /close`, `POST /anular`, pendientes, `GET /list` (`limit/skip`, `kardex_mov`), `GET /resumen`, media del boleto, ediciones, `GET /pdf` / `GET /txt` / `GET /export`, `/scale/{id}/live`, `POST /update` (peso manual), consulta por boleto. `[PENDIENTE: v1.0 da POST /pendientes, POST /scale/{id}/live (GET en §5), POST /get-by-bolete y filtros de dispositivos (is_simulada/protocolo/origen) en /list; confirmar los verbos, los nombres y los filtros reales.]` |
| Catálogos / inventario | `catalogo.py`, `inventario.py`, `flota.py`, `directorio.py`, `conceptos_inventario.py`, `conceptos_kardex.py` | CRUD por entidad (`/inventario/productos`, `/inventario/categorias`, `/inventario/almacenes`, `/flota/marcas`, `/flota/modelos`, `/directorio/transportes`, `/conceptos-inventario`, `/conceptos-kardex` con filtros `activo/signo`), siempre filtrado por `id_empresa`. Ajuste manual: `POST /inventario/ajustes`. |
| Reportes | `reports.py`, `exports.py` | `/reports/daily`, `/monthly`, `/vehicle`, `/kardex-saldo`, `/kardex-detalle`, `/transportista`, `/tercero`, `/peso-rango`, `/comparativo-mensual`; `/exports/excel`, `/exports/pdf`. |
| Dispositivos | `balanzas`, `semaforos.py`, `camaras.py`, `indicadores.py`, `barreras.py`, `vinculos.py`, `dispositivos.py` | CRUD + `descubrir` / `probar` / `estado` / `comando` / `automatico` (semáforos), `snapshot` / `capturar` (cámaras), `enlazar` (indicadores), `/vinculos/*`, `/barreras/*`. Filtros `q`, `activo`, `is_simulad(a/o)`, `protocolo`, `origen`, `control_automatico`. |
| Central / panel | `servidor.py`, `activacion.py`, `seguridad.py`, `sync.py` | `/cuentas`, `/licencias`, `/panel/*`, `/sync/push`, `/sync/status`, `/sync/pull`, `/sync/usuarios-pendientes`, `/sync/marcar-entregados`, `/matriz`, `/activacion/llaves` (ADMIN), `/activacion/validar` (sin auth). Rutas de sync verificadas (`sync.py`): `POST /sync/push`, `GET /sync/status`, `GET /sync/pull`, `GET /sync/usuarios/pendientes`, `POST /sync/usuarios/entregados`. `[PENDIENTE: confirmar las rutas de las llaves y de /panel/*.]` |
| Soporte | `entorno.py`, `auditoria.py`, `backups.py`, `notificaciones.py`, `archivos.py` | `GET /environment` (`postgres`, `motor`, `central.timeout_s`, `central.max_intentos`), `GET /auditoria` (filtros; ADMIN/AUDITOR), `/backups/*`, `/notificaciones/*`, `/archivos`. |
| `main.py` | — | `GET /api/v1/health`, `GET /metrics`, `/docs`, `/redoc`, `/openapi.json` (según `API_DOCS_ENABLED`; `openapi.json` no depende de la bandera). |

**Errores**: 400 (llave inválida, pendiente duplicado), 401/403 (autenticación/rol), 404 (recurso no encontrado o de otra empresa), 409 (dependencias: serie, concepto, indicador enlazado), 422 (validación: coherencia ID↔signo, signo↔cantidad, foto obligatoria), 503 (esquema pendiente `esquema_mssql_pendiente`, sin driver `sqlserver_sin_drivers`, sin conexión `sqlserver_sin_conexion`).

`[PENDIENTE: esquemas de request/response por endpoint; referenciar /openapi.json como contrato formal.]`

#### 6.3.2 Contratos internos de cliente

- **i18n**: `translations.dart` (es/en/pt) y `app/core/i18n.py` (`t()`, `resolve_lang()`); idioma por `?idioma=` / `Accept-Language`. `[PENDIENTE: número de claves — v1.0 dice ~1086; AGENTS.md dice 621.]`
- **Configuración de estación**: `config.json` = `{api_base_url, rol}`.

---

## 7. Diseño de seguridad y control de acceso

### 7.1 Autenticación y autorización

| Mecanismo | Detalle |
|-----------|---------|
| Autenticación | JWT HS256 (`sub` = email, `jti`), `SECRET_KEY` aleatoria por instalación; refresco con `POST /refresh-token`. `[PENDIENTE: expiración del access token y del refresh token.]` |
| Contraseñas | bcrypt. |
| Roles | ADMIN / OPERADOR / AUDITOR (`TRABAJADOR` → `OPERADOR`). |
| Autorización | Matriz `seguridad_matrix.py`: módulo × rol → `ver`/`editar`/`ninguno`; ADMIN siempre `editar`. |
| Multi-tenancy | `id_empresa` del JWT en cada consulta (REG-05); un recurso de otra empresa → 404. |
| Activación de estación | Llave `BS-XXXX-XXXX-XXXX` de un solo uso; sin llave válida la máquina no recibe cuenta. |
| Licencia | Firma Ed25519 verificada con `LICENSE_PUBLIC_KEY_PATH`; anti-replay con `nonce`/`server_time`. |
| Sesiones | Tope `DEMO`=3; el resto según `max_sesiones`. |

Brechas de autorización conocidas (§9.2.3): **#10** `SUPERVISOR` (corregido el 2026-12-09: ahora solo ADMIN); **#11** búsqueda de producto sin `id_empresa` (corregido el 2026-12-09; la numeración de `sync_service` sigue global por la UNIQUE de `numero_boleto`). `[PENDIENTE: decidir la corrección de ambas y añadir tests de aislamiento.]`

### 7.2 Protección de datos sensibles

| Dato | Protección |
|------|------------|
| Contraseñas de usuario | Hash bcrypt. |
| Llaves de activación | SHA-256 + `codigo_preview`. |
| Tokens de restablecimiento | Hash; un solo uso. `[PENDIENTE: algoritmo y vigencia (PASSWORD_RESET_*).]` |
| Contraseña de cámara | Se guarda y **nunca** se devuelve por la API (`password_configurada`). `[PENDIENTE: confirmar si se guarda cifrada o en claro.]` |
| Tokens JWT, llaves e impresora en el cliente | `secure_storage` (cifrado). |
| Claves Ed25519 de firma | Nunca se commitean; en CI se generan en el runner. |
| Logs | Sin datos sensibles; `login-central` no registra cuerpo ni contraseña. |
| Credenciales de SQL Server | Contraseña saneada en los mensajes de error 503. |
| Métricas | Sin `id_empresa` (REG-13). |
| Respaldos | `pg_dump -Fc` / GFS. `[PENDIENTE: cifrado de los backups.]` |

### 7.3 Consideraciones de seguridad en la arquitectura

- **Superficie LAN**: la API escucha en `0.0.0.0:8000` y abre `ufw`. `[PENDIENTE: TLS (P3) — sin TLS, los JWT viajan en claro por la LAN.]`
- **Documentación de la API**: expuesta en las estaciones **por diseño** (`API_DOCS_ENABLED=true`); `false` en la central. Para restringirla debe exigirse autenticación.
- **Rate limiting**: ventana deslizante en memoria, no compartida entre workers (D5).
- **Fail-fast en producción**: validadores de `config.py`.
- **Auditoría**: tabla `auditoria` con acción, entidad, usuario, IP y UTC (no repudio).
- **Inmutabilidad metrológica**: el peso capturado no se edita; las ediciones y anulaciones se auditan.
- **Actuadores sin decisión**: el semáforo y la barrera obedecen y nunca alteran el boleto.

---

## 8. Trazabilidad de requisitos

### 8.1 Matriz de trazabilidad requisitos → diseño

Fuente de los IDs: `docs/requisitos/MATRIZ_TRAZABILIDAD.md` (según v1.0).

| IDs | Requisito | Sección SDD | Evidencia |
|-----|-----------|-------------|-----------|
| REQ-FN-AUTH-001…003 | Registro / login / login-central | §5.1.3, §6.3.1, §7.1 | `auth.py` |
| REQ-FN-WEIGH-001…004 | Entrada / salida / anulación / pendientes | REG-01…04, §5.1.1, §5.3 | `weighing_service.py` |
| REQ-FN-SYNC-001/002 | Push / status offline | REG-10, §5.1.4 | `sync.py`, `sync_service.py` |
| REQ-FN-LIC-001/002 | Licencia y llaves | REG-08/09, §6.2.1, §7.1 | `license_client.py`, `activacion.py` |
| REQ-NF-SEC-001, RB-* | Multi-tenancy y permisos | REG-05/07, §7 | `seguridad_matrix.py` |
| REQ-NF-OBS-001, INT-101/102 | Métricas y alertas | AR-010, §9.2.1 | `monitoring.py`, `deploy/observability/` |
| REQ-NF-BAL-001 | Básculas multi-marca | AR-005, §5.1.2, §6.2.2 | `scale_parser.py`, `scale_hal.py` |
| REQ-NF-I18N-001…006, REQ-NF-ONB-001…015 | Idiomas y onboarding | §6.3.2, §3.6.1 | `translations.dart`, `station_config.dart` |
| REQ-NF-PERF-001, REQ-NF-MET-001 | Latencia y metrología | §2.1, §8.2 | benchmarks, `scale_parser.py` |
| REQ-FN-001…022 (spec 001) | Tipografía y ticket | REG-11, §6.1.3 | `specs/001-tipografia-config/` |
| RB-WEIGH-003, RB-KAR-001/007 | Anti-duplicidad y kardex | REG-01/03 | `weighing_service.py` |
| `[PENDIENTE: ID]` | Cámaras / fotos de placa | §5.1.2, §4.2.1 | `camara_hal.py`, `camaras.py` |
| `[PENDIENTE: ID]` | Semáforo de pesaje | §5.1.2, §5.3.3 | `semaforo_service.py`, `semaforo_hal.py` |
| `[PENDIENTE: ID]` | Indicadores y vínculos | §5.1.2 | `indicadores.py`, `vinculos.py` |
| `[PENDIENTE: ID]` | Barreras | §5.1.2 | `barreras.py` |
| `[PENDIENTE: ID]` | Conceptos de kardex y ajuste manual | §4.2.1, §6.3.1 | `conceptos_kardex.py`, `inventario.py` |
| `[PENDIENTE: ID]` | Auditoría consultable | §7.3, §6.3.1 | `auditoria.py` |
| `[PENDIENTE: ID]` | Backups GFS | §9.2.1 | `backup_service.py` |
| `[PENDIENTE: ID]` | SQL Server (Fase 1/2) | AR-002, §4.1.3 | `db_engine.py` |

`AR-001…AR-012` son identificadores **propios de este SDD**; `docs/requisitos/CONVENCIONES.md` prescribe el prefijo `AR-*` pero todavía no lo ha asignado. `[PENDIENTE: matriz inversa diseño → requisito y estado de verificación por fila.]`

### 8.2 Estrategia de verificación y validación del diseño

| Atributo | Mecanismo de diseño | Verificación |
|----------|---------------------|--------------|
| Rendimiento | Paginación con consultas constantes (`_enriquecer_pesajes_lista`), caché de esquema de 60 s, sesiones de báscula persistentes, timeouts de I/O. | `scripts/seed_volumen.py` (50k boletos, 11 endpoints) y `scripts/benchmark_concurrencia.py`: p50 `/weighing/list` ≈ 40 ms con 1 operador; p95 ≈ 200 ms con 10; techo ~40–45 req/s; 0 errores 5xx hasta 50 operadores; `/health` ≈ 660 req/s. |
| Seguridad | JWT, bcrypt, Ed25519, matriz de permisos, `id_empresa`, fail-fast. | `tests/test_monitoring.py` (sin `id_empresa`); tests de aislamiento multi-tenant; tests verificados por mutación. |
| Metrología | Peso inmutable, estabilidad, tolerancia 105 % (`TOLERANCIA_CAPACIDAD = 1.05`), UTC, auditoría de ediciones. | Tests de cálculo y edición; E2E de UI del ciclo completo. |
| Fiabilidad | Cola offline, 3 reintentos de sync, timeouts (`asyncio.wait_for(writer.wait_closed(), 2.0)`), `threading.Lock` por puerto. | Tests del HAL con TCP/PTY reales; E2E de sync. `[PENDIENTE: v1.0 cita «backoff exponencial en I/O de hardware» sin parámetros.]` |
| Mantenibilidad | Capas desacopladas, funciones puras (parser, semáforo, placa, conceptos). | `ruff`, `mypy`, `flutter analyze`. |
| Funcional E2E | Stub firmante del LM; E2E de UI con xvfb. | `pytest tests/e2e` (34); `integration_test/pesaje_flow_test.dart` (1). |

**Niveles de prueba**

| Nivel | Backend | Frontend |
|-------|---------|----------|
| Unitario / widget | `pytest -m "not e2e"` | `flutter test` |
| Integración (BD real) | PostgreSQL `balansoft_ws_test`; SQL Server con marca `mssql` | — |
| E2E | `tests/e2e` (stub del LM) | `integration_test/pesaje_flow_test.dart` |
| Mutación | Reglas críticas (anti-duplicidad, kardex, semáforo, placa) | Idem |

**Conteos (sin unificar en v1.0)**

| Fuente | Backend rápidos | E2E | `mssql` | Frontend |
|--------|-----------------|-----|---------|----------|
| v1.0 §7.3 (CI) / AGENTS.md | 1163 (o 1102) | 34 | 3 | 484 / 508 |
| v1.0 §8 (conteo estático, no ejecutado) | 998 funciones `test_` en 54 archivos | 34 | 3 | ~537 en 69 archivos |

`[PENDIENTE: ejecutar las suites sobre HEAD 51bb142 y registrar el conteo real; v1.0 no las ejecutó porque la BD de tests no estaba disponible.]`

**Criterios de aceptación del diseño** `[PENDIENTE: definir umbrales de cobertura y el criterio de salida por release.]`

---

## 9. Apéndices y glosario

### 9.1 Glosario de términos técnicos

| Término | Definición |
|---------|------------|
| Boleto | Registro de pesaje con 4 estados (`PENDIENTE → CERRADO/MODIFICADO → ANULADO`) y número de serie `TA-…`. |
| Kardex | Movimiento de inventario: `10` ingreso (+), `60` despacho (−), `00` saldo inicial; conceptos 0–99 en `conceptos_kardex`, de los que 0/10/60 son del sistema. |
| Contra-asiento | Movimiento de kardex inverso que se registra al anular un boleto cerrado. |
| HAL | Capa que oculta los detalles de serie/TCP/Bluetooth/ffmpeg: `scale_hal`, `barrera_hal`, `camara_hal`, `indicador_hal`, `semaforo_hal`. |
| Indicador | Terminal de peso que muestra y transmite la lectura; distinto de la báscula física. |
| Semáforo | Torre de 3 luces + zumbador; actuador de salida que no decide. |
| WServer | Binario PyInstaller one-file que sirve la API local y levanta la BD de la estación. |
| LM / SGLB | License Manager; servicio externo con firma Ed25519. |
| Offline-first | La estación opera con SQLite local y una cola de sincronización idempotente. |
| Serie de numeración | `TA-00000001…` por empresa, con bloqueo; no reutilizable. |
| Ticket canónico | Tabla de 5 columnas `(etiqueta | Fec,Hrs | CAMIÓN | REMOLQUE | TOTAL)`. |
| CONSTITUTION | Reglas invariables REG-01…REG-13. |
| Rol de estación | `SERVIDOR` (titular, con WServer) u `OPERADOR` (cliente ligero). |
| `SERVIDOR_LOCAL` / `LOCAL` | Rol del dispositivo en la central. |
| `naive_utc` | `datetime` en UTC sin `tzinfo`, para columnas sin zona horaria. |

### 9.2 Material de referencia adicional

#### 9.2.1 Observabilidad (`backend/deploy/observability/`)

| Componente | Configuración | Propósito |
|------------|---------------|-----------|
| Prometheus | Job `balansoft-api` → `/metrics` (si `METRICS_ENABLED`) | *Scrape* cada 15 s. |
| Métricas | `balansoft_http_requests_total`, `balansoft_api_latency_seconds`, `balansoft_pesajes_total`, `balansoft_license_errors_total`, `balansoft_active_users` | `_normalize_path()` sustituye los IDs por `{id}`; ninguna lleva `id_empresa`. |
| Alertas | 8 reglas | v1.0 lista: caída de la API, latencia p95 > 200 ms, 5xx > 5/min, 4xx > 20/min, licencia, pesajes detenidos > 5 min, sync atascada, disco de BD > 80 %. `[PENDIENTE: confirmar contra alerts/balansoft-alerts.yml; AGENTS.md cita «sin uso» y no «sync atascada»/«disco».]` |
| Alertmanager | Receptor `null` en dev; silencia los síntomas cuando la API está caída | `[PENDIENTE: receptor de producción (canal de notificación pendiente).]` |
| Grafana | Datasource + dashboard de 7 paneles | Solo lectura. |
| Logging | Consola + archivo rotado por tamaño; `LOG_FORMAT=text|json`; `backend/deploy/balansoft-ws.logrotate` | Rotación de logs. |
| Backups (separado de logging) | GFS: `BACKUP_RETENTION_DAYS` (0 = sin límite), `BACKUP_KEEP_DAILY=7`, `BACKUP_KEEP_WEEKLY=5`, `BACKUP_KEEP_MONTHLY=12` | Retención de respaldos. |

Diagnóstico rápido: si `/metrics` responde 503, revisar `METRICS_ENABLED`; si `GET /environment` no muestra `motor`, revisar la detección del prefijo en `db_engine.py`.

#### 9.2.2 Integración continua (`.github/workflows/ci.yml`)

| Job | Depende de | Pasos |
|-----|------------|-------|
| backend | — | `uv sync --all-groups`, `ruff check app tests`, `mypy tests/`, `pytest -q -m "not e2e"` |
| e2e | backend | Claves Ed25519 generadas en el runner; `pytest tests/e2e` |
| frontend | — `[PENDIENTE: confirmar; v1.0 dice «cuatro jobs encadenados»]` | `flutter analyze`, `flutter test` |
| e2e-flutter | backend + frontend | Dependencias de escritorio Linux (GTK, CMake, Ninja, `libsecret-1-dev`), `scripts/e2e_flutter.sh up`, `xvfb-run -a flutter test integration_test/pesaje_flow_test.dart -d linux`, un reintento; en caso de fallo vuelca `api.log`/`lm.log`. |

Variables: `LM_STUB_PRIVATE_KEY_PATH`/`LICENSE_PRIVATE_KEY_PATH`, `TEST_DATABASE_URL`, `E2E_EMAIL`/`E2E_PASS` (modo instalada), `E2E_BASE_URL` / `E2E_API_PORT`, `METRICS_ENABLED`/`API_DOCS_ENABLED`.

#### 9.2.3 Desviaciones entre la documentación y el código (`HEAD 51bb142`)

Las contradicciones deben resolverse en los documentos de origen. Este SDD solo las registra.

| # | Tema | Documentación | Código / estado real |
|---|------|---------------|----------------------|
| 1 | Versión y conteos | `AGENTS.md`: cabecera 3.34 e historial 3.35; 1163 / 1102 tests; 484 frontend. | Conteo estático: 998 `test_` + 34 E2E; ~537 en frontend. Sin ejecutar. |
| 2 | Esquema | `AGENTS.md`: 31/33 tablas, migraciones 001–030; `MANEJO_DB.md`: 26/29/34. | Local 34; servidor 10; T-SQL 37; migraciones 001–034. |
| 3 | Dispositivos | `AGENTS.md` 3.33: `dispositivos_screen.dart` eliminada. | Existe con pestañas (incluye Barreras); índices 13 y 23–29. |
| 4 | Setup | `AGENTS.md` 3.14: wizard y `/setup` eliminados. | Persisten `/setup` y `setup_screen.dart`. |
| 5 | i18n | 621 claves por idioma. | ~1086 entradas por idioma. |
| 6 | Sync | *Push* vía `/sync/push`. | Flutter hace el *push* con `/weighing/create`; `syncPush/syncPull` sin uso. |
| 7 | Licencia/planes | `PRD.md`, `TERMINOS_CONDICIONES.md` y `USO-API.md` mantienen Básico/Premium. | WS no limita por plan. |
| 8 | Indicadores | `DISPOSITIVOS.md`: salida esclava, puerto no editable. | Entidad propia + vínculo (`indicador_bridge.py`, migración 034). |
| 9 | Entorno | `MANEJO_DB.md`: `/api/v1/entorno`. | `/api/v1/environment`. |
| 10 | Roles | 3 roles. | **Corregido (2026-12-09):** `pesajes.py` y `dependencies.py` ya no usan `SUPERVISOR`; solo ADMIN. |
| 11 | Multi-tenancy | Toda consulta con `id_empresa`. | **Corregido (2026-12-09):** `_registrar_kardex` y `_aplicar_tolerancia` (`weighing_service.py`) filtran el producto por `id_empresa` (`tests/test_weighing_aislamiento_producto.py`). `sync_service._asignar_numero_boleto` sigue leyendo todos los números **a propósito**: `numero_boleto` es UNIQUE global y un máximo por empresa provocaría colisiones. |
| 12 | Documentos | `IMPLEMENTADO.md` vigente; `CONTRADICCIONES.md` exigido. | `IMPLEMENTADO.md` eliminado con el legado (2026-12-09); `CONTRADICCIONES.md` no existe. |
| 13 | Atajos | `Alt+I` = inventario (`INPUTS_MAP`) / ingresos (`NAV`). | Colisión pendiente. |
| 14 | Pendientes | D5, D7, D8, P1/P3–P8, T10b. | Sin cerrar. |

#### 9.2.4 Referencias normativas

Ver §1.3.

> **Documento vivo:** actualizar al cambiar la arquitectura, los contratos, el esquema o las reglas invariables. Cerrar cada `[PENDIENTE: …]` con evidencia del código antes de pasar el estado a «Vigente».
