import secrets
import string
from datetime import datetime
from datetime import datetime
from datetime import timedelta
from datetime import timezone

from app.core.configuration.loader import settings
from app.core.security.passwords.passwords import generar_clave_hash


def generar_pin_recuperacion() -> dict:
    """
    Genera un PIN temporal para recuperación de contraseña.
    """

    caracteres = string.digits

    pin = "".join(
        secrets.choice(caracteres) for _ in range(settings.PASSWORD_RESET_PIN_LENGTH)
    )

    ahora = datetime.now(tz=timezone.utc)

    fecha_expira_pin = ahora + timedelta(minutes=settings.APP_RECOVERY_EXPIRATION_TIME)

    return {
        "pin": pin,
        "pin_hash": generar_clave_hash(pin),
        "fecha_expira_pin": fecha_expira_pin,
    }
