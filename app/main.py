from fastapi import FastAPI

app = FastAPI(
    title="FastWallet",
    description="Учебный кошелёк на FastAPI + PostgreSQL.",
    version="0.1.0",
)

# Подключаем маршруты пользователей (создание и просмотр кошелька)
from app.api.routes.users import router as users_router
from app.api.routes.wallets import router as wallets_router
from app.api.routes.auth import router as auth_router

app.include_router(users_router, prefix="/api")
app.include_router(wallets_router, prefix="/api")
app.include_router(auth_router, prefix="/api")

@app.get("/", include_in_schema=False)
def read_root() -> dict:
    """Простой корневой эндпоинт для проверки запуска."""
    return {"app": "FastWallet", "version": "0.1.0"}
