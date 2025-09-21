# app/tests/test_wallet.py

def _register(client, email, password="secret123", full_name="Test", currency="RUB") -> dict:
    """
    Регистрирует пользователя через /api/auth/register.
    Возвращает dict пользователя.
    """
    resp = client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "full_name": full_name, "currency": currency},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _token(client, username, password) -> str:
    """
    Получает JWT-токен через /api/auth/token.
    """
    resp = client.post(
        "/api/auth/token",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_create_user_and_wallet(client):
    """
    Проверяем, что создаётся пользователь и кошелёк со стартовым балансом 0.00.
    """
    user = _register(client, email="u1@example.com", password="secret1")
    tok = _token(client, username="u1@example.com", password="secret1")

    resp = client.get(f"/api/wallets/{user['id']}", headers={"Authorization": f"Bearer {tok}"})
    assert resp.status_code == 200, resp.text
    wallet = resp.json()
    assert wallet["user_id"] == user["id"]
    assert wallet["balance"] == "0.00"
    assert wallet["currency"] == "RUB"


def test_deposit_and_withdraw_ok(client):
    """
    Happy-path: пополнение и списание.
    """
    user = _register(client, email="u2@example.com", password="secret2")
    tok = _token(client, username="u2@example.com", password="secret2")
    auth = {"Authorization": f"Bearer {tok}"}

    # Пополнение 150.25
    resp = client.post(
        f"/api/wallets/{user['id']}/deposit",
        json={"amount": "150.25", "description": "deposit"},
        headers=auth,
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["wallet"]["balance"] == "150.25"
    assert data["transaction"]["type"] == "deposit"

    # Списание 50.25 -> баланс 100.00
    resp = client.post(
        f"/api/wallets/{user['id']}/withdraw",
        json={"amount": "50.25", "description": "withdraw"},
        headers=auth,
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["wallet"]["balance"] == "100.00"
    assert data["transaction"]["type"] == "withdraw"


def test_withdraw_insufficient_funds(client):
    """
    Ошибка при попытке списать больше, чем есть на балансе.
    """
    user = _register(client, email="u3@example.com", password="secret3")
    tok = _token(client, username="u3@example.com", password="secret3")
    auth = {"Authorization": f"Bearer {tok}"}

    # Баланс 0.00 — ожидаем 400
    resp = client.post(
        f"/api/wallets/{user['id']}/withdraw",
        json={"amount": "1.00"},
        headers=auth,
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["detail"] == "Недостаточно средств"
