from dataclasses import dataclass, field

from seedgen_core.foundation.data.seedgen_data import SeedGenData
from seedgen_core.endpoint.context.abstract.endpoint_context import EndpointContext
from seedgen_core.endpoint.context.abstract.shared_context import SharedContext
from seedgen_core.endpoint.context.built_in.request_context import RequestContext
from seedgen_core.endpoint.context.built_in.technical_context import TechnicalContext


@dataclass
class ExecutionContext(SeedGenData):
    endpoint_context: EndpointContext = field(
        default_factory=EndpointContext,
    )

    shared_context: SharedContext = field(
        default_factory=SharedContext,
    )

    request_context: RequestContext = field(
        default_factory=RequestContext,
    )

    technical_context: TechnicalContext = field(
        default_factory=TechnicalContext,
    )
