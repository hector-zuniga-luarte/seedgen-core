from typing import Any

from seedgen_core.endpoint.request.seedgen_request import SeedGenRequest
from seedgen_core.endpoint.response.seedgen_response import SeedGenResponse


class SteelyDanRequest(SeedGenRequest):
    cantidad: int = 0


class SteelyDanResponse(SeedGenResponse):
    # usuario: str = None
    total_discos_solicitados: int = 0
    discos_solicitados: list[dict[str, Any]] = []

    @classmethod
    def example(cls) -> dict:
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "usuario": "usuario@seedgen.cl",
            "total_discos_solicitados": 3,
            "discos_solicitados": [
                {
                    "año": 1972,
                    "album": "Can't Buy a Thrill",
                    "cantidad_canciones": 10,
                    "canciones": [
                        "1. Do It Again",
                        "2. Dirty Work",
                        "3. Kings",
                        "4. Midnite Cruiser",
                        "5. Only a Fool Would Say That",
                        "6. Reelin' In The Years",
                        "7. Fire in the Hole",
                        "8. Brooklyn (Owes the Charmer Under Me)",
                        "9. Change of the Guard",
                        "10. Turn That Heartbeat Over Again",
                    ],
                },
                {
                    "año": 1973,
                    "album": "Countdown to Ecstasy",
                    "cantidad_canciones": 8,
                    "canciones": [
                        "1. Bodhisattva",
                        "2. Razor Boy",
                        "3. The Boston Rag",
                        "4. Your Gold Teeth",
                        "5. Show Biz Kids",
                        "6. My Old School",
                        "7. Pearl of teh Quarter",
                        "8. King of the World",
                    ],
                },
                {
                    "año": 1974,
                    "album": "Pretzel Logic",
                    "cantidad_canciones": 11,
                    "canciones": [
                        "1. Rikki Don't Lose That Number",
                        "2. Night By Night",
                        "3. Any Major Dude Will Tell You",
                        "4. Barrytown",
                        "5. East St. Louis Toodle-Oo",
                        "6. Parker's Band",
                        "7. Through with Buzz",
                        "8. Pretzel Logic",
                        "9. With a Gun",
                        "10. Charlie Freak",
                        "11. Monkey Your Soul",
                    ],
                },
            ],
        }
