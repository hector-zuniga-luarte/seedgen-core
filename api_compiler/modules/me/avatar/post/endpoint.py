import hashlib

from io import BytesIO
from PIL import Image, UnidentifiedImageError
from fastapi import APIRouter, status, Depends, File, UploadFile, HTTPException

from app.core.transport.dependencies.payload import dependencia_payload
from app.core.configuration.paths import USER_AVATAR_DIR
from app.core.configuration.loader import settings
from app.core.framework.routing.endpoint_route import EndpointRoute

ROUTE = EndpointRoute.route(__file__)
PREFIX_ROUTE = EndpointRoute.prefix_route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Cargar el avatar del usuario autenticado."
DESCRIPTION = "Permite cargar una imagen de avatar para el usuario autenticado. La imagen es validada y convertida automáticamente a formato WEBP."

MAX_FILE_SIZE = settings.AVATAR_MAX_FILE_SIZE_BYTES
ALLOWED_CONTENT_TYPES = set(settings.AVATAR_ALLOWED_MIME_TYPES)

router = APIRouter()


@router.post(
    ROUTE,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "description": (
                "El archivo enviado no cumple las validaciones " "requeridas."
            ),
        },
    },
)
async def cargar_avatar(
    archivo: UploadFile = File(
        ...,
        description=("Archivo de imagen con extensiones JPG, JPEG, PNG, WEBP."),
    ),
    payload: dict = Depends(dependencia_payload(PREFIX_ROUTE)),
):

    id_usuario = payload.get("id_usuario")

    if archivo.content_type not in ALLOWED_CONTENT_TYPES:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "El formato del archivo no es permitido. Se permiten archivos con tipos MIME: "
                f"{', '.join(settings.AVATAR_ALLOWED_MIME_TYPES)}."
            ),
        )

    contenido = await archivo.read()

    if len(contenido) > settings.AVATAR_MAX_FILE_SIZE_BYTES:

        max_size_kb = settings.AVATAR_MAX_FILE_SIZE_BYTES // 1024
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"El archivo supera el tamaño máximo permitido " f"de {max_size_kb} KB."
            ),
        )

    try:

        imagen = Image.open(BytesIO(contenido))

        imagen.verify()

        imagen = Image.open(BytesIO(contenido))

    except (
        UnidentifiedImageError,
        OSError,
    ):

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "El archivo enviado no es una imagen válida "
                f"o no corresponde a un formato permitido "
                f"({', '.join(settings.AVATAR_ALLOWED_EXTENSIONS)})."
            ),
        )

    width, height = imagen.size

    if width > settings.AVATAR_MAX_WIDTH or height > settings.AVATAR_MAX_HEIGHT:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"La imagen no puede superar los {settings.AVATAR_MAX_WIDTH}×"
                f"{settings.AVATAR_MAX_HEIGHT} px."
            ),
        )

    if width < settings.AVATAR_MIN_WIDTH or height < settings.AVATAR_MIN_HEIGHT:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"La imagen debe tener al menos {settings.AVATAR_MIN_WIDTH}×"
                f"{settings.AVATAR_MIN_HEIGHT} px."
            ),
        )

    imagen = imagen.convert("RGB")

    buffer_webp = BytesIO()

    imagen.save(
        buffer_webp,
        format="WEBP",
        quality=85,
        method=6,
    )

    contenido_webp = buffer_webp.getvalue()

    hash_avatar = hashlib.sha256(contenido_webp).hexdigest()[:16]

    for archivo_existente in USER_AVATAR_DIR.glob(f"{id_usuario}_*.webp"):

        archivo_existente.unlink(missing_ok=True)

    nombre_archivo = f"{id_usuario}_{hash_avatar}.webp"

    ruta_avatar = USER_AVATAR_DIR / nombre_archivo

    ruta_avatar.write_bytes(contenido_webp)

    return {"avatar_url": (f"/usuarios/" f"{id_usuario}/" f"foto/" f"{hash_avatar}")}
