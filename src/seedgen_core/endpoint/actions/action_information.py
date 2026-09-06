from dataclasses import dataclass

from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class ActionInformation(SeedGenData):
    http_status_code: int
    http_status_description: str
    action_id: str
