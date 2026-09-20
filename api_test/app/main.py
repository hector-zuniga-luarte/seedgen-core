from fastapi import FastAPI
from pathlib import Path

from app.endpoints.technical_error import router as technical_error
from app.endpoints.public import router as public_router
from app.endpoints.authenticaded import router as authenticaded_router
from app.endpoints.authenticated_params import router as authenticaded_router_params
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.execution.manager.seedgen_error_handler import seedgen_error_handler
from seedgen_core.endpoint.logging.seedgen_logger import SeedGenLogger

api = FastAPI(
    title="seedGen API test",
    version="0.1.0",
)


logger = SeedGenLogger(
    log_path=Path("logs"),
)

api.state.seedgen_logger = logger

api.add_exception_handler(
    SeedGenError,
    seedgen_error_handler,
)

api.include_router(public_router)
api.include_router(authenticaded_router)
api.include_router(authenticaded_router_params)
api.include_router(technical_error)
