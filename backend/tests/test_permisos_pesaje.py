"""Permisos de peso manual y anulación en pesajes.py.

Regresión: los conjuntos incluían "SUPERVISOR", un rol que el CHECK de
``usuarios.rol`` no admite (ADMIN/OPERADOR/AUDITOR).
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.v1.endpoints import pesajes

ROLES_VALIDOS = {"ADMIN", "OPERADOR", "AUDITOR"}


def _user(rol: str) -> SimpleNamespace:
    return SimpleNamespace(rol=rol)


@pytest.mark.parametrize(
    "permisos", [pesajes._PERMISOS_PESO_MANUAL, pesajes._PERMISOS_ANULACION]
)
def test_permisos_solo_usan_roles_validos(permisos: frozenset[str]) -> None:
    assert permisos <= ROLES_VALIDOS
    assert "SUPERVISOR" not in permisos


def test_admin_puede_peso_manual_y_anular() -> None:
    pesajes._verificar_peso_manual(True, _user("ADMIN"))  # type: ignore[arg-type]
    pesajes._verificar_anulacion(_user("ADMIN"))  # type: ignore[arg-type]


@pytest.mark.parametrize("rol", ["OPERADOR", "AUDITOR"])
def test_no_admin_no_puede_peso_manual(rol: str) -> None:
    with pytest.raises(HTTPException) as exc:
        pesajes._verificar_peso_manual(True, _user(rol))  # type: ignore[arg-type]
    assert exc.value.status_code == 403


@pytest.mark.parametrize("rol", ["OPERADOR", "AUDITOR"])
def test_no_admin_no_puede_anular(rol: str) -> None:
    with pytest.raises(HTTPException) as exc:
        pesajes._verificar_anulacion(_user(rol))  # type: ignore[arg-type]
    assert exc.value.status_code == 403


@pytest.mark.parametrize("rol", ["OPERADOR", "AUDITOR"])
def test_peso_de_bascula_no_exige_permiso(rol: str) -> None:
    pesajes._verificar_peso_manual(False, _user(rol))  # type: ignore[arg-type]


# --- require_catalog_manager (app/api/dependencies.py) ---------------------

from app.api.dependencies import require_catalog_manager  # noqa: E402


async def test_admin_gestiona_catalogos() -> None:
    user = _user("ADMIN")
    assert await require_catalog_manager(user) is user  # type: ignore[arg-type]


@pytest.mark.parametrize("rol", ["OPERADOR", "AUDITOR", "SUPERVISOR"])
async def test_no_admin_no_gestiona_catalogos(rol: str) -> None:
    with pytest.raises(HTTPException) as exc:
        await require_catalog_manager(_user(rol))  # type: ignore[arg-type]
    assert exc.value.status_code == 403
