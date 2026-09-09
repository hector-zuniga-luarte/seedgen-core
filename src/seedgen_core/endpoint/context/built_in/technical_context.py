from dataclasses import dataclass
from dataclasses import field
from datetime import datetime
from datetime import timezone as datetime_timezone
from zoneinfo import ZoneInfo

from seedgen_core.configuration.settings_loader import settings
from seedgen_core.foundation.data.seedgen_data import SeedGenData
from seedgen_core.foundation.utils.stopwatch import Stopwatch
from seedgen_core.endpoint.context.classes.elapsed_time import ElapsedTime
from seedgen_core.endpoint.context.classes.http import Http
from seedgen_core.endpoint.context.classes.timestamp import Timestamp


@dataclass
class TechnicalContext(SeedGenData):

    timestamp: Timestamp = field(
        default_factory=Timestamp,
    )

    elapsed_time: ElapsedTime = field(
        default_factory=lambda: ElapsedTime(
            value=0,
            unit="ms",
        ),
    )

    http: Http = field(
        default_factory=Http,
    )

    def __post_init__(self):
        self._stopwatch = Stopwatch()
        self._stopwatch.start()

    def init(self) -> None:

        local_timezone = ZoneInfo(
            settings.SEEDGEN_TIMEZONE,
        )

        local_now = datetime.now(
            local_timezone,
        )

        local_formatted = local_now.strftime(
            settings.SEEDGEN_DATETIME_SECONDS_FORMAT,
        )

        offset = local_now.utcoffset()

        self.timestamp = Timestamp(
            local_formatted=local_formatted,
            local=local_now,
            timezone=settings.SEEDGEN_TIMEZONE,
            utc=local_now.astimezone(datetime_timezone.utc),
            offset=offset.total_seconds() if offset is not None else None,
        )

    def snapshot(self, request) -> None:

        elapsed = self._stopwatch.elapsed()

        self.elapsed_time = ElapsedTime(
            value=elapsed,
            unit="ms",
        )

        client_ip = None

        if request.client is not None:
            client_ip = request.client.host

        self.http = Http(
            client_ip=client_ip,
            forwarded_for=request.headers.get("x-forwarded-for"),
            host=request.headers.get("host"),
            scheme=request.url.scheme,
            http_version=request.scope.get("http_version"),
            user_agent=request.headers.get("user-agent"),
            referer=request.headers.get("referer"),
        )
