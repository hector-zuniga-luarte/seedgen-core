import re
import unicodedata
from typing import Any

FORBIDDEN = {
    "password",
    "passwd",
    "pwd",
    "contrasena",
    "contraseña",
    "clave",
    "secret",
    "clientsecret",
    "clientsecretkey",
    "token",
    "accesstoken",
    "refreshtoken",
    "bearertoken",
    "apikey",
    "accesskey",
    "claveacceso",
    "privatekey",
    "credential",
    "credentials",
    "credencial",
    "credenciales",
    "currentpassword",
    "newpassword",
    "confirmpassword",
    "oldpassword",
    "newpasswd",
    "currentpasswd",
    "confirmpasswd",
}

HIDDEN_VALUES = {
    "password": "[HIDDEN PASSWORD]",
    "passwd": "[HIDDEN PASSWORD]",
    "pwd": "[HIDDEN PASSWORD]",
    "contrasena": "[HIDDEN PASSWORD]",
    "clave": "[HIDDEN PASSWORD]",
    "secret": "[HIDDEN SECRET]",
    "clientsecret": "[HIDDEN SECRET]",
    "token": "[HIDDEN TOKEN]",
    "accesstoken": "[HIDDEN TOKEN]",
    "refreshtoken": "[HIDDEN TOKEN]",
    "bearertoken": "[HIDDEN TOKEN]",
    "apikey": "[HIDDEN API KEY]",
    "accesskey": "[HIDDEN API KEY]",
    "claveacceso": "[HIDDEN API KEY]",
    "privatekey": "[HIDDEN PRIVATE KEY]",
    "credential": "[HIDDEN CREDENTIALS]",
    "credentials": "[HIDDEN CREDENTIALS]",
    "credencial": "[HIDDEN CREDENTIALS]",
    "credenciales": "[HIDDEN CREDENTIALS]",
    "currentpassword": "[HIDDEN PASSWORD]",
    "newpassword": "[HIDDEN PASSWORD]",
    "confirmpassword": "[HIDDEN PASSWORD]",
    "oldpassword": "[HIDDEN PASSWORD]",
    "newpasswd": "[HIDDEN PASSWORD]",
    "currentpasswd": "[HIDDEN PASSWORD]",
    "confirmpasswd": "[HIDDEN PASSWORD]",
}


EXCEPTIONS = {
    "accesstoken",
}


def hidden_value(normalized_key: str) -> str:
    return HIDDEN_VALUES.get(
        normalized_key,
        "[HIDDEN VALUE]",
    )


def _normalize_name(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name.lower())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]", "", normalized)


def filter_sensitive_data(
    data: Any,
    include_exceptions: bool = False,
) -> Any:
    """
    Filters sensitive fields recursively.

    Exceptions are considered only when explicitly enabled.
    """
    if isinstance(data, dict):
        filtered = {}

        for key, value in data.items():
            if isinstance(key, str):
                normalized_key = _normalize_name(key)

                if normalized_key in FORBIDDEN:
                    if include_exceptions and normalized_key in EXCEPTIONS:
                        filtered[key] = filter_sensitive_data(
                            value,
                            include_exceptions=include_exceptions,
                        )
                    else:
                        filtered[key] = hidden_value(normalized_key)
                else:
                    filtered[key] = filter_sensitive_data(
                        value,
                        include_exceptions=include_exceptions,
                    )

        return filtered

    if isinstance(data, list):
        return [
            filter_sensitive_data(
                item,
                include_exceptions=include_exceptions,
            )
            for item in data
        ]

    if isinstance(data, tuple):
        return tuple(
            filter_sensitive_data(
                item,
                include_exceptions=include_exceptions,
            )
            for item in data
        )

    return data
