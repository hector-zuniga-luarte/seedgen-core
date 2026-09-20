from fastapi import APIRouter, Request
import asyncio

from seedgen_core.execution.manager.seedgen_endpoint_execution_manager import seedgen

router = APIRouter()


@router.get("/public")
@seedgen()
async def public(request: Request):

    await asyncio.sleep(1.5)

    return {"message": "Hola desde seedgen api public"}
