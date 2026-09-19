from fastapi import APIRouter, status, Depends
from app.core.transport.dependencies.payload import dependencia_payload
from app.core.configuration.paths import USER_AVATAR_DIR
from app.core.configuration.loader import settings
from app.core.framework.routing.endpoint_route import EndpointRoute

from .schemas import MeAvatarResponse

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtener la metadata del avatar del usuario autenticado."
DESCRIPTION = "Obtener la URL cacheable del avatar del usuario autenticado junto con las políticas de carga soportadas."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=MeAvatarResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
)
async def obtener_avatar(
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
):
    id_usuario = payload.get("id_usuario")

    archivo_avatar = next(
        USER_AVATAR_DIR.glob(f"{id_usuario}_*.webp"),
        None,
    )

    avatar_url = None

    if archivo_avatar is not None:

        hash_avatar = archivo_avatar.stem.split(
            "_",
            1,
        )[1]

        avatar_url = f"/usuarios/" f"{id_usuario}/" f"foto/" f"{hash_avatar}"

    return {
        "resource": {
            "avatar_url": avatar_url,
        },
        "policies": {
            "allowed_extensions": settings.AVATAR_ALLOWED_EXTENSIONS,
            "allowed_mime_types": settings.AVATAR_ALLOWED_MIME_TYPES,
            "max_file_size_bytes": settings.AVATAR_MAX_FILE_SIZE_BYTES,
            "min_width": settings.AVATAR_MIN_WIDTH,
            "min_height": settings.AVATAR_MIN_HEIGHT,
            "max_width": settings.AVATAR_MAX_WIDTH,
            "max_height": settings.AVATAR_MAX_HEIGHT,
        },
    }
