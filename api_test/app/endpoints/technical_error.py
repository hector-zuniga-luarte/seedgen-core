from fastapi import APIRouter, Request

from seedgen_core.execution.manager.seedgen_endpoint_execution_manager import seedgen

router = APIRouter()


@router.get("/technical-error")
@seedgen(debug=True)
async def technical_error(request: Request):

    result = 10 / 0

    return result
