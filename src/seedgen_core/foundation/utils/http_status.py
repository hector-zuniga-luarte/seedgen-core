from fastapi import status

HTTP_STATUS_NAMES = {
    value: name
    for name, value in status.__dict__.items()
    if name.startswith("HTTP_") and isinstance(value, int)
}


def get_http_status_name(http_status_code: int) -> str:
    return HTTP_STATUS_NAMES.get(
        http_status_code,
        f"HTTP_{http_status_code}_UNKNOWN",
    )
