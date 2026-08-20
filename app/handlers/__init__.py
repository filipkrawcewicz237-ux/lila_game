from aiogram import Router

from app.handlers import admin, intention, menu, play, settings, start
from app.payments.handlers import router as payments_router


def setup_routers() -> Router:
    root = Router(name="root")
    root.include_router(start.router)
    root.include_router(admin.router)
    root.include_router(payments_router)
    root.include_router(intention.router)
    root.include_router(settings.router)
    root.include_router(play.router)
    root.include_router(menu.router)
    return root
