from dataclasses import dataclass

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class ErrorPublicInformation(SeedGenData):
    http_status_code: int
    http_status_description: str
    error_id: str
    error_type: str
    message: str
