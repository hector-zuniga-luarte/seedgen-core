from dataclasses import dataclass

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class Http(SeedGenData):
    client_ip: str | None = None
    forwarded_for: str | None = None
    host: str | None = None
    scheme: str | None = None
    http_version: str | None = None
    user_agent: str | None = None
    referer: str | None = None
