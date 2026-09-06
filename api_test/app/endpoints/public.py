from fastapi import APIRouter
import asyncio

from seedgen_core.execution.seedgen_endpoint_execution_manager import seedgen

router = APIRouter()


@router.get("/public")
@seedgen()
async def public():

    await asyncio.sleep(2)

    return {"message": "Hola desde seedgen api public"}
