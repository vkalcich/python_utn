"""Test de integración de la capa de controladores: flujo completo con JWT y roles.
Usa la app real (routers, dependencias, handlers de errores) con el storage en memoria."""
import pytest
from fastapi.testclient import TestClient

from config.InMemoryUnitOfWork import InMemoryUnitOfWork
from config.dependencies import get_uow
from main import app
from repository.memory.MemoryStore import MemoryStore


@pytest.fixture
def client():
    store = MemoryStore()
    app.dependency_overrides[get_uow] = lambda: InMemoryUnitOfWork(store)
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _registrar_y_loguear(client, email: str, rol: str) -> dict:
    r = client.post("/api/v1/usuarios/", json={
        "nombre": "Test", "apellido": "User", "email": email, "password": "claveSegura123", "rol": rol,
    })
    assert r.status_code == 201, r.text
    r = client.post("/api/v1/auth/login", data={"username": email, "password": "claveSegura123"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


EVENTO = {"nombre": "Recital", "categoria": "musica", "fecha": "2099-01-01T21:00:00",
          "sectores": [{"nombre": "Campo", "precio": 1000, "capacidad": 10}]}


def test_flujo_completo_con_roles(client):
    organizador = _registrar_y_loguear(client, "org@mail.com", "Organizador")
    cliente = _registrar_y_loguear(client, "cli@mail.com", "Cliente")

    # Sin token: 401 con el header estándar
    r = client.post("/api/v1/eventos/", json=EVENTO)
    assert r.status_code == 401
    assert r.headers["WWW-Authenticate"] == "Bearer"

    # Token inválido: 401
    assert client.post("/api/v1/eventos/", json=EVENTO,
                       headers={"Authorization": "Bearer xxx"}).status_code == 401

    # Un cliente no puede crear eventos: 403
    assert client.post("/api/v1/eventos/", json=EVENTO, headers=cliente).status_code == 403

    # El organizador crea el evento y queda como dueño
    r = client.post("/api/v1/eventos/", json=EVENTO, headers=organizador)
    assert r.status_code == 201
    evento = r.json()
    yo = client.get("/api/v1/auth/me", headers=organizador).json()
    assert evento["id_organizador"] == yo["id"]

    # La búsqueda es pública
    assert client.get("/api/v1/eventos/").json()["total"] == 1

    # Un organizador no puede comprar; el cliente sí
    compra = {"id_evento": evento["id"], "id_sector": evento["sectores"][0]["id"], "cantidad_entradas": 2}
    assert client.post("/api/v1/ventas/", json=compra, headers=organizador).status_code == 403
    r = client.post("/api/v1/ventas/", json=compra, headers=cliente)
    assert r.status_code == 201
    assert r.json()["total"] == 2000

    # Historiales: cada uno ve lo suyo
    assert len(client.get("/api/v1/usuarios/me/entradas", headers=cliente).json()) == 1
    assert client.get(f"/api/v1/eventos/{evento['id']}/ventas", headers=organizador).json()["entradas_vendidas"] == 2
    assert client.get(f"/api/v1/eventos/{evento['id']}/ventas", headers=cliente).status_code == 403

    # Otro organizador no puede tocar el evento ajeno
    otro = _registrar_y_loguear(client, "otro@mail.com", "Organizador")
    assert client.delete(f"/api/v1/eventos/{evento['id']}", headers=otro).status_code == 403


def test_login_incorrecto(client):
    _registrar_y_loguear(client, "ana@mail.com", "Cliente")

    r = client.post("/api/v1/auth/login", data={"username": "ana@mail.com", "password": "mal"})

    assert r.status_code == 401
    assert r.json()["detail"] == "Email o contraseña incorrectos"
