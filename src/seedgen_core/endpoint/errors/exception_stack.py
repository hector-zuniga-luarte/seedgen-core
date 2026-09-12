import traceback
from pathlib import Path


from seedgen_core.endpoint.errors.datatypes import ExceptionStackItem


def build_exception_stack(
    ex: Exception,
    application_root: Path = Path("app"),
) -> list[ExceptionStackItem]:
    """
    Builds the propagation stack of an exception using
    only frames belonging to the application.
    """

    # Retrieve only application frames.
    frames = []

    for frame in traceback.extract_tb(ex.__traceback__):
        file_path = Path(frame.filename).resolve()

        try:
            parts = file_path.parts
            index = parts.index(application_root.name)

            relative_path = Path(*parts[index:]).as_posix()

            frames.append(
                (
                    frame,
                    relative_path,
                    Path(relative_path).with_suffix("").as_posix().replace("/", "."),
                )
            )

        except ValueError:
            # Frame belonging to an external library.
            continue

    stack = []

    for level, (frame, file, module) in zip(
        range(len(frames), 0, -1),
        reversed(frames),
    ):
        stack.append(
            {
                "level": level,
                "file": file,
                "module": module,
                "function": frame.name,
                "line": frame.lineno,
                "instruction": frame.line.strip() if frame.line else None,
            }
        )

    return stack
