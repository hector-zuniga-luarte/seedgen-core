from dataclasses import dataclass
from datetime import timedelta

from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.foundation.data.seedgen_data import SeedGenData


@dataclass
class SeedGenTokenParam(SeedGenData):
    endpoint_context: EndpointContext
    expires_in: timedelta
    purpose: str
