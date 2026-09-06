from time import perf_counter


class Stopwatch:

    def __init__(self):
        self._start = None

    def start(self) -> None:
        self._start = perf_counter()

    def elapsed(self) -> float:
        if self._start is None:
            return 0

        return (perf_counter() - self._start) * 1000
