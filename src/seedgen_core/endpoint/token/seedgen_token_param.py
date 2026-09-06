from dataclasses import dataclass
from datetime import timedelta

from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.endpoint.context.abstract.shared_context import SharedContext
from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class SeedGenTokenParam(SeedGenData):
    endpoint_context: EndpointContext
    shared_context: SharedContext
    expires_in: timedelta
