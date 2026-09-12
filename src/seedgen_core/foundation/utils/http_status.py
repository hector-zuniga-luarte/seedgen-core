from fastapi import status

HTTP_STATUS_NAMES = {
    value: name
    for name, value in status.__dict__.items()
    if name.startswith("HTTP_") and isinstance(value, int)
}


def get_http_status_name(cod_http: int) -> str:
    return HTTP_STATUS_NAMES.get(
        cod_http,
        f"HTTP_{cod_http}_UNKNOWN",
    )
