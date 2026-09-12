from fastapi import FastAPI

from app.endpoints.technical_error import router as technical_error
from app.endpoints.public import router as public_router
from app.endpoints.authenticaded import router as authenticaded_router
from app.endpoints.authenticated_params import router as authenticaded_router_params

api = FastAPI(
    title="seedGen API test",
    version="0.1.0",
)


api.include_router(public_router)
api.include_router(authenticaded_router)
api.include_router(authenticaded_router_params)
api.include_router(technical_error)
