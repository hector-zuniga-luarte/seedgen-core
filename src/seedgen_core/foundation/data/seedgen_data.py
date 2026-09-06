from dataclasses import asdict
from dataclasses import dataclass

from fastapi.encoders import jsonable_encoder


@dataclass
class SeedGenData:

    def to_dict(self) -> dict:
        return jsonable_encoder(asdict(self))
