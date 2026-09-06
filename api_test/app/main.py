from fastapi import FastAPI

from app.endpoints.public import router as public_router
from app.endpoints.authenticaded import router as authenticaded_router

api = FastAPI(
    title="seedGen API test",
    version="0.1.0",
)


api.include_router(public_router)
api.include_router(authenticaded_router)
