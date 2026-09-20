from contextvars import ContextVar
from pathlib import Path

_application_root: ContextVar[Path] = ContextVar(
    "seedgen_application_root",
)


class SeedGenCompilationContext:

    @staticmethod
    def set_application_root(
        application_root: Path,
    ):
        return _application_root.set(
            application_root,
        )

    @staticmethod
    def application_root() -> Path:

        try:
            return _application_root.get()

        except LookupError:
            raise RuntimeError("seedGen application root is not available.")

    @staticmethod
    def reset(
        token,
    ) -> None:

        _application_root.reset(token)
