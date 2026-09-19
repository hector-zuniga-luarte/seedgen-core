from fastapi import APIRouter, status, Depends

from app.core.transport.dependencies.payload import dependencia_payload
from app.core.configuration.paths import USER_AVATAR_DIR
from app.core.framework.routing.endpoint_route import EndpointRoute

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_204_NO_CONTENT
SUMMARY = "Eliminar el avatar del usuario autenticado"
DESCRIPTION = "Elimina el archivo avatar actual del usuario autenticado."

router = APIRouter()


@router.delete(
    ROUTE,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
)
async def eliminar_avatar(
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
):

    id_usuario = payload.get("id_usuario")

    for archivo_existente in USER_AVATAR_DIR.glob(f"{id_usuario}_*.webp"):

        archivo_existente.unlink(missing_ok=True)
