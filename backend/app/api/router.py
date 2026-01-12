from fastapi import APIRouter

from app.api.v1 import admin as admin_routes
from app.api.v1 import basic_settings as basic_settings_routes
from app.api.v1 import orders as orders_routes
from app.api.v1 import production as production_routes
from app.api.v1 import routes as v1_routes
from app.api.v1 import users as users_routes

api_router = APIRouter()
api_router.include_router(v1_routes.router, prefix="", tags=["v1"])
api_router.include_router(users_routes.router, prefix="")
api_router.include_router(basic_settings_routes.router, prefix="")
api_router.include_router(admin_routes.router, prefix="")
api_router.include_router(orders_routes.router, prefix="")
api_router.include_router(production_routes.router, prefix="")
