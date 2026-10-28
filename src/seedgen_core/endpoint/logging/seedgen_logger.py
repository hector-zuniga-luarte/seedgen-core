from datetime import datetime
from pathlib import Path
import json
from zoneinfo import ZoneInfo

from seedgen_core.configuration.settings_loader import settings
from seedgen_core.endpoint.actions.seedgen_action import SeedGenAction
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.execution.security.filter_sensitive_data import (
    filter_sensitive_data,
)


class SeedGenLogger:
    """
    Provides the logging mechanism used by seedGen.

    The logger does not build or enrich execution information.
    Actions and errors already contain their complete execution
    context when they reach this class.

    The logger is intentionally independent from database
    persistence and other external logging systems.

    For now, seedGen supports file-based JSON Lines logging.
    """

    def __init__(self, log_path: Path):
        self.log_path = Path(log_path)

    def log_action(self, action: SeedGenAction) -> None:
        """
        Records a successful seedGen endpoint execution.
        """
        self._write(
            action.to_dict(),
            "actions",
        )

    def log_error(self, error: SeedGenError) -> None:
        """
        Records a seedGen endpoint execution that ended with an error.
        """
        self._write(
            error.to_dict(),
            "errors",
        )

    def _write(
        self,
        data: dict,
        log_type: str,
    ) -> None:
        """
        Writes one structured event as a JSON Lines record.

        Each execution produces exactly one JSON object per line,
        making the log suitable for both human inspection and
        later machine processing.
        """

        # Hide sensitive data from the log to avoid accidental exposure of secrets with no exceptions considered.
        data = filter_sensitive_data(
            data,
            include_exceptions=False,
        )

        self.log_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        date = datetime.now(ZoneInfo(settings.SEEDGEN_TIMEZONE)).strftime("%Y-%m-%d")

        file_path = self.log_path / f"{date}_{log_type}.jsonl"

        with file_path.open(
            "a",
            encoding="utf-8",
        ) as file:
            file.write(
                json.dumps(
                    data,
                    ensure_ascii=False,
                )
                + "\n"
            )
