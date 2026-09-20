from pathlib import Path

from fastapi import FastAPI

from seedgen_core.compiler.seedgen_api_compiler import (
    SeedGenAPICompiler,
)
from seedgen_core.endpoint.logging.seedgen_logger import SeedGenLogger

compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules"),
)

api = FastAPI()

compiled_api.mount(api)

logger = SeedGenLogger(
    log_path=Path("logs"),
)

api.state.seedgen_logger = logger
