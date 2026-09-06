from dataclasses import dataclass
from datetime import datetime

from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.endpoint.context.abstract.shared_context import SharedContext
from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class SeedGenToken(SeedGenData):
    token: str
    endpoint_context: EndpointContext
    shared_context: SharedContext
    expires_at: datetime
