import json

def _register(client, email="auth_user@example.com", password="secret123", full_name="AuthUser", currency="RUB"):
    """
    Регистрирует пользователя через /api/auth/register.
    Возвращает dict с полями пользователя.
    """
    resp = client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "full_name": full_name, "currency": currency},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _get_token(client, username, password):
    """
    Получает JWT-токен через /api/auth/token.
    Возвращает строку токена.
    """
    resp = client.post(
        "/api/auth/token",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "access_token" in data
    return data["access_token"]


def test_register_and_token_ok(client):
    """
    Регистрация пользователя и получение валидного токена.
    """
    user = _register(client, email="u_auth1@example.com", password="p@ssw0rd1")
    token = _get_token(client, username="u_auth1@example.com", password="p@ssw0rd1")
    assert isinstance(token, str) and len(token) > 10

    # Доступ к своему кошельку с токеном
    resp = client.get(f"/api/wallets/{user['id']}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200, resp.text
    wallet = resp.json()
    assert wallet["user_id"] == user["id"]
    assert wallet["balance"] == "0.00"


def test_token_invalid_credentials(client):
    """
    Ошибка при неверных учётных данных.
    """
    _register(client, email="u_auth2@example.com", password="goodpass")
    resp = client.post(
        "/api/auth/token",
        data={"username": "u_auth2@example.com", "password": "badpass"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Неверные учетные данные"


def test_protected_requires_token(client):
    """
    Защищённые роуты должны требовать токен.
    """
    u = _register(client, email="u_auth3@example.com", password="goodpass3")
    resp = client.get(f"/api/wallets/{u['id']}")
    assert resp.status_code in (401, 403)  # FastAPI/Starlette возвращают 401 при отсутствии токена


def test_cannot_access_foreign_wallet(client):
    """
    Пользователь не может обратиться к чужому кошельку: 404 (маскировка ресурса).
    """
    u1 = _register(client, email="u_auth4@example.com", password="goodpass4")
    u2 = _register(client, email="u_auth5@example.com", password="goodpass5")

    token_u1 = _get_token(client, username="u_auth4@example.com", password="goodpass4")

    # Пользователь u1 пытается открыть кошелёк u2
    resp = client.get(f"/api/wallets/{u2['id']}", headers={"Authorization": f"Bearer {token_u1}"})
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Кошелёк не найден"
