from fastapi import APIRouter
from fastapi import HTTPException
from fastapi import Path
from fastapi import status
from fastapi.responses import FileResponse

from app.core.configuration.paths import USER_AVATAR_DIR
from app.core.framework.routing.endpoint_route import EndpointRoute

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Obtiene la foto cacheable de un usuario"
DESCRIPTION = (
    "Devuelve la foto de perfil de un usuario utilizando una URL "
    "inmutable basada en hash para permitir cacheo agresivo "
    "en navegador y CDN."
)

router = APIRouter()


@router.get(
    ROUTE,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        SUCCESS_STATUS_CODE: {
            "description": "Foto del usuario",
            "content": {
                "image/webp": {},
            },
            "headers": {
                "Cache-Control": {
                    "description": (
                        "Directiva de cacheo agresivo para recursos " "inmutables."
                    ),
                    "schema": {
                        "type": "string",
                        "example": ("public, max-age=31536000, immutable"),
                    },
                },
            },
        },
        status.HTTP_404_NOT_FOUND: {
            "description": (
                "La foto solicitada no existe o el hash no coincide "
                "con un recurso válido."
            ),
        },
    },
)
async def obtener_foto(
    id_usuario: int = Path(
        ...,
        description="Identificador único del usuario.",
        examples=[15],
    ),
    hash: str = Path(
        ...,
        description=(
            "Hash único asociado al contenido de la foto. "
            "Se utiliza para invalidar caché automáticamente "
            "cuando la imagen cambia."
        ),
        examples=["95f868297284b95a"],
    ),
):

    ruta_foto = USER_AVATAR_DIR / f"{id_usuario}_{hash}.webp"

    if not ruta_foto.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La foto solicitada no existe",
        )

    return FileResponse(
        path=ruta_foto,
        media_type="image/webp",
        headers={
            "Cache-Control": ("public, max-age=31536000, immutable"),
        },
    )
