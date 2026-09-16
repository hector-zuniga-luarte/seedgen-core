from pathlib import Path

from seedgen_core.endpoint.logging.seedgen_logger import SeedGenLogger


class SeedGenConfiguration:
    def __init__(
        self,
        log_path: Path | str,
    ):
        self.logger = SeedGenLogger(log_path=log_path)
