from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.core.configuration.loader import settings
from app.core.framework.execution.seedgen_endpoint import ProcessResult
from app.core.framework.execution.seedgen_endpoint import seedgen_execute
from app.core.framework.decorators.endpoint_control import seedgen
from app.core.framework.decorators.at_least import at_least
from app.core.persistence.db.database import get_db_session
from app.core.security.passwords.passwords import verificar_valor_hash
from app.core.security.jwt.token_manager import generar_token
from app.core.foundation.services.tema_visual import obtener_nom_modo_visual
from app.core.foundation.utils.formato import formatea_fecha
from app.core.foundation.utils.formato import formatea_fecha_hora_local_al_minuto
from app.core.foundation.utils.fechas import ahora_utc
from app.core.foundation.utils.fechas import interpretar_como_utc
from app.core.transport.responses._resources.types import STANDARD_RESPONSES
from app.core.transport.responses._resources.types import STANDARD_ERROR_RESPONSES
from app.core.errors.error_raise import raise_seedgen_error
from app.core.framework.routing.endpoint_route import EndpointRoute

from app.objects.usuario._resources.services import get_usuario_by_email
from app.objects.perfil.model import PerfilModel
from app.objects.entidad.model import EntidadModel
from app.objects._resources.canonical import get_model_instance
from app.objects.param._resources.services import valor_parametro

from app.modules.autenticacion.login.post._resources.services import (
    registrar_intento_fallido,
)

from ..._resources.schemas import LoginRequest
from ..._resources.schemas import LoginResponse

ROUTE = EndpointRoute.route(__file__)
SUCCESS_STATUS_CODE = status.HTTP_200_OK
SUMMARY = "Autenticar usuario y contraseña."
DESCRIPTION = (
    "Autentica un usuario y contraseña retornando el respectivo token "
    "en caso de ser exitosa junto con información para configurar "
    "la interfaz del usuario."
)

MIN_EXECUTION_TIME_MS = 2_000

router = APIRouter()


@router.post(
    ROUTE,
    response_model=LoginResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **LoginResponse.openapi_response(),
        },
    },
)
@at_least(MIN_EXECUTION_TIME_MS)
@seedgen()
async def login(
    entrada: LoginRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
) -> LoginResponse:

    # El status y el mensaje de error son los mismos para todos los errores de autenticación,
    # para no dar pistas a un atacante sobre cuál fue el error específico.
    HTTP_400_ERROR_USUARIO = status.HTTP_400_BAD_REQUEST
    MENSAJE_ERROR = "Autenticación incorrecta."

    async def init() -> None:
        # Recuperamos el usuario en base al e-mail
        usuario = await get_usuario_by_email(
            session,
            entrada.email,
        )

        if not usuario:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="No existe el usuario en el sistema.",
            )

        # Con el usuario recuperamos la entidad a la que pertenece
        entidad = await get_model_instance(
            session,
            EntidadModel,
            cod_entidad=usuario.cod_entidad,
        )

        if not entidad:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="La entidad a la que pertenece el usuario no existe en el sistema.",
            )

        # Con el usuario recuperamos su perfil
        perfil = await get_model_instance(
            session,
            PerfilModel,
            id_perfil=usuario.id_perfil,
        )

        if not perfil:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="El perfil del usuario no existe en el sistema.",
            )

        # Guardamos el contexto de ejecución del endpoint
        request.state.usuario = usuario
        request.state.entidad = entidad
        request.state.perfil = perfil

    async def validate() -> None:
        usuario = request.state.usuario

        if not usuario.activo:
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="El usuario no está activo en el sistema.",
            )

        if usuario.fecha_fin_vig is not None and usuario.fecha_fin_vig < date.today():
            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico=f"El usuario ha sobrepasado la fecha de fin de vigencia en el sistema (fecha_fin_vig = {formatea_fecha(usuario.fecha_fin_vig)}).",
            )

        fecha_bloq_hasta = interpretar_como_utc(usuario.fecha_bloq_hasta)

        if fecha_bloq_hasta is not None and fecha_bloq_hasta > ahora_utc():
            # Registramos el intento fallido de manera de ir escalando el tiempo de bloqueo de acuerdo a la política definida.
            await registrar_intento_fallido(usuario.id)

            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje="Usuario bloqueado temporalmente por intentos fallidos.",
                mensaje_tecnico=f"El usuario está bloqueado porque aún no se cumple el tiempo de bloqueo respectivo por sobrepasar la cantidad de intentos fallidos (máximos intentos fallidos = {settings.MAX_CANT_INTENTOS_FALLIDOS}; fecha fin de bloqueo = {formatea_fecha_hora_local_al_minuto(usuario.fecha_bloq_hasta)})",
            )

        if not verificar_valor_hash(
            entrada.clave,
            usuario.clave_hash,
        ):
            # Registramos el intento fallido obligándolo a persistir en la base de datos dado que por ser manejado como error hará rollback en la sesión principal.
            await registrar_intento_fallido(usuario.id)

            raise_seedgen_error(
                cod_http=HTTP_400_ERROR_USUARIO,
                mensaje=MENSAJE_ERROR,
                mensaje_tecnico="Contraseña incorrecta.",
            )

        # Conexión exitosa, reseteamos los valores de control de bloqueo por intentos fallidos
        usuario.cant_intento_fallido = 0
        usuario.fecha_bloq_hasta = None

    async def process() -> ProcessResult:
        # Recuperamos desde el request para poder usar estos objetos
        usuario = request.state.usuario
        perfil = request.state.perfil
        entidad = request.state.entidad

        # Datos mínimos para token
        datos_token = {
            "sub": str(usuario.id_usuario),
            "email": usuario.email,
            "nom_completo": f"{usuario.nom} {usuario.primer_apellido} {usuario.segundo_apellido or ''}".strip(),
            "id_perfil": usuario.id_perfil,
            "nom_perfil": perfil.nom,
            "cod_entidad": usuario.cod_entidad,
            "nom_entidad": entidad.nom,
        }

        # Generamos access token
        access_token = generar_token(datos_token, tipo="access")

        # Generamos refresh token (más largo o distinto tiempo de expiración)
        refresh_token = generar_token(datos_token, tipo="refresh")

        # Recuperamos los datos del sistema
        nom_sistema = await valor_parametro(
            session, cod_param=1, valor_por_defecto="seedGen app"
        )

        # Determinamos el modo del tema visual de la entidad
        cod_modo_visual = entidad.cod_modo_tema_visual

        # Recuperamos el nombre del modo del tema visual en base al código que es lo que se retorna (standard/light/dark)
        nom_modo_visual = await obtener_nom_modo_visual(cod_modo_visual, session)

        result_persist = {
            "usuario": usuario,
            "entidad": entidad,
            "perfil": perfil,
        }

        result_respond = {
            "autenticado": True,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "nom_sistema": nom_sistema,
            "cod_entidad": entidad.cod_entidad,
            "nom_entidad": entidad.nom,
            "id_perfil": perfil.id_perfil,
            "nom_perfil": perfil.nom,
            "color_primary": entidad.color_primary,
            "color_primary_foreground": entidad.color_primary_foreground,
            "tema_visual_dual": entidad.tema_visual_dual,
            "modo_tema_visual": nom_modo_visual,
            "logo": entidad.logo,
            "logo_dark": entidad.logo_dark,
            "logo_icono": entidad.logo_icono,
            "placeholder_usuario": entidad.placeholder_usuario,
            "id_usuario": usuario.id_usuario,
            "email": usuario.email,
            "nom_preferido": usuario.nom_preferido,
            "primer_apellido": usuario.primer_apellido,
            "segundo_apellido": usuario.segundo_apellido,
            "nom": usuario.nom,
            "nom_completo": datos_token["nom_completo"],
        }

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        usuario = result.persist["usuario"]
        entidad = result.persist["entidad"]
        perfil = result.persist["perfil"]

        # Persistimos contexto para auditoría
        request.state.id_usuario = usuario.id_usuario
        request.state.email = usuario.email
        request.state.cod_entidad = usuario.cod_entidad
        request.state.nom_entidad = entidad.nom
        request.state.id_perfil = usuario.id_perfil
        request.state.nom_perfil = perfil.nom

    async def respond(result: ProcessResult) -> LoginResponse:
        return LoginResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
