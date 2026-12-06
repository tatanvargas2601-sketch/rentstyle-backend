from datetime import datetime, timedelta
from unittest.mock import MagicMock

import jwt as _jwt
import pytest
from flask import Flask

from app.config.settings import Config
from app.models import Usuarios
from app.routes.auth_bp import normalize_role_name
from app.routes.usuarios_bp import serialize_usuario
from app.utils.auth_middleware import admin_required

SECRET = "test-secret-key-rentstyle"


@pytest.fixture
def app_minima(monkeypatch):
    """Mini-app Flask: solo SECRET_KEY y contexto de request. Sin BD ni blueprints."""
    monkeypatch.setattr(Config, "SECRET_KEY", SECRET)
    mini = Flask(__name__)
    mini.config["SECRET_KEY"] = SECRET
    return mini


def _usuario_mock(nombre, correo, rol_nombre):
    usuario = Usuarios(
        nombre=nombre,
        documento="1234567890",
        correo=correo,
        Contrasena="hashed_password",
        idRol=1,
    )
    usuario.idUsuario = 1
    usuario.rol = MagicMock()
    usuario.rol.nombre = rol_nombre
    return usuario


def _token(app_or_rol, rol=None, expira_en=timedelta(hours=1), clave=SECRET):
    if rol is None:
        rol_val = app_or_rol
        secret_val = clave
    else:
        rol_val = rol
        secret_val = app_or_rol.config.get("SECRET_KEY", clave)
    payload = {"rol": rol_val, "exp": datetime.utcnow() + expira_en}
    return _jwt.encode(payload, secret_val, algorithm="HS256")


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        ("admin", "admin"),
        ("Administrador", "admin"),
        ("  ADMIN ", "admin"),
        ("empleado", "empleado"),
        ("cliente", "user"),
        ("", "user"),
        (None, "user"),
        (123, "user"),
    ],
)
def test_unit01_normalize_role_name(entrada, esperado):
    assert normalize_role_name(entrada) == esperado


def test_unit02_serialize_usuario_no_expone_contrasena():
    usuario = _usuario_mock("Admin Test", "admin@rentstyle.com", "admin")
    data = serialize_usuario(usuario)
    assert "Contrasena" not in data


def test_unit08_normalize_role_name_valores_vacios():
    assert normalize_role_name("   ") == "user"


def test_unit09_normalize_role_name_mayusculas_mixtas():
    assert normalize_role_name("eMpLeAdO") == "empleado"


def test_unit10_serialize_usuario_mantiene_campos_seguros():
    usuario = _usuario_mock("User Test", "test@rentstyle.com", "user")
    data = serialize_usuario(usuario)
    assert data["correo"] == "test@rentstyle.com"
    assert data["rol_nombre"] == "user"


def _vista_protegida():
    @admin_required
    def vista():
        return "ok", 200

    return vista


def test_unit03_admin_required_sin_token(app_minima):
    vista = _vista_protegida()
    with app_minima.test_request_context("/"):
        resp = vista()
        status = resp[1] if isinstance(resp, tuple) else resp.status_code
        assert status in (401, 403)


def test_unit04_admin_required_rechaza_cliente(app_minima):
    vista = _vista_protegida()
    token = _token("user")
    with app_minima.test_request_context(
        "/", headers={"Authorization": f"Bearer {token}"}
    ):
        resp = vista()
        status = resp[1] if isinstance(resp, tuple) else resp.status_code
        assert status in (401, 403)


def test_unit05_admin_required_rechaza_empleado(app_minima):
    vista = _vista_protegida()
    token = _token("empleado")
    with app_minima.test_request_context(
        "/", headers={"Authorization": f"Bearer {token}"}
    ):
        resp = vista()
        status = resp[1] if isinstance(resp, tuple) else resp.status_code
        assert status in (401, 403)


def test_unit06_admin_required_rechaza_token_expirado(app_minima):
    vista = _vista_protegida()
    token = _token("admin", expira_en=timedelta(seconds=-10))
    with app_minima.test_request_context(
        "/", headers={"Authorization": f"Bearer {token}"}
    ):
        resp = vista()
        status = resp[1] if isinstance(resp, tuple) else resp.status_code
        assert status in (401, 403)


def test_unit07_admin_required_acepta_admin(app_minima):
    vista = _vista_protegida()
    token = _token("admin")
    with app_minima.test_request_context(
        "/", headers={"Authorization": f"Bearer {token}"}
    ):
        resp = vista()
        status = resp[1] if isinstance(resp, tuple) else resp.status_code
        assert status == 200


def test_int01_reporte_rechaza_trimestre_invalido(client, app):
    headers = {"Authorization": "Bearer " + _token(app, "admin")}
    response = client.get(
        "/api/reportes/trimestral/excel?year=2026&quarter=5", headers=headers
    )
    assert response.status_code == 400


def test_int02_reporte_exige_parametro_year(client, app):
    headers = {"Authorization": "Bearer " + _token(app, "admin")}
    response = client.get("/api/reportes/trimestral/excel?quarter=1", headers=headers)
    assert response.status_code in (400, 422)


def test_int03_crear_rol_exige_admin(client):
    response = client.post("/api/roles", json={"nombre": "supervisor"})
    assert response.status_code in (401, 403)


def test_int04_admin_flujo_completo_reporte_valido(client, app):
    headers = {"Authorization": "Bearer " + _token(app, "admin")}
    response = client.get(
        "/api/reportes/trimestral/excel?year=2026&quarter=1", headers=headers
    )
    assert response.status_code in (200, 404)
