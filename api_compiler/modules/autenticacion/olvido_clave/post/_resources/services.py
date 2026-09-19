from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.objects.usuario.model import UsuarioModel


async def guardar_pin_recuperacion(
    session: AsyncSession,
    usuario: UsuarioModel,
    pin_hash: str,
    fecha_expira_pin: datetime,
) -> None:
    """
    Guarda el PIN de recuperación del usuario.
    """

    usuario.pin_hash = pin_hash
    usuario.fecha_expira_pin = fecha_expira_pin

    await session.commit()
