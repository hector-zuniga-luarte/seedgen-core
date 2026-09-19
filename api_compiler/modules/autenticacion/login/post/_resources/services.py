from datetime import datetime
from datetime import timezone
from datetime import timedelta

from app.core.persistence.db.database import async_session
from app.core.configuration.loader import settings

from app.objects.usuario.model import UsuarioModel
from app.objects._resources.canonical import get_model_instance

from .services import async_session


def calcular_bloqueo(intentos_fallidos: int) -> int:
    """
    Retorna la cantidad de minutos de bloqueo según intentos fallidos.

    Ejemplo con MAX_CANT_INTENTOS_FALLIDOS = 3

    intento 1 -> no bloqueo
    intento 2 -> no bloqueo
    intento 3 -> 5 min
    intento 4 -> 30 min
    intento 5+ -> 1440 min
    """

    if intentos_fallidos < settings.MAX_CANT_INTENTOS_FALLIDOS:
        return 0

    exceso = intentos_fallidos - settings.MAX_CANT_INTENTOS_FALLIDOS

    if exceso == 0:
        return settings.POLITICA_ESCALAMIENTO_BLOQUEO[0]

    if exceso == 1:
        return settings.POLITICA_ESCALAMIENTO_BLOQUEO[1]

    return settings.POLITICA_ESCALAMIENTO_BLOQUEO[2]


# El registro de un intento fallido se obliga a persistir en la base de datos.
async def registrar_intento_fallido(id_usuario: int):

    async with async_session() as session:
        async with session.begin():

            usuario = await get_model_instance(
                session,
                UsuarioModel,
                id=id_usuario,
            )

            usuario.cant_intento_fallido += 1

            minutos_bloqueo = calcular_bloqueo(usuario.cant_intento_fallido)

            if minutos_bloqueo > 0:

                # reinicia castigo desde este momento
                usuario.fecha_bloq_hasta = datetime.now(timezone.utc) + timedelta(
                    minutes=minutos_bloqueo
                )
