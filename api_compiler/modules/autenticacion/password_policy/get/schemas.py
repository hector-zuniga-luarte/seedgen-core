from app.core.transport.requests.seedgen_request import SeedGenRequest
from app.core.transport.responses.seedgen_response import SeedGenResponse


class PasswordRequirement(SeedGenRequest):
    code: str
    regex: str
    message: str


class PasswordPolicyResponse(SeedGenResponse):
    regex: str
    requirements: list[PasswordRequirement]

    class Config:
        from_attributes = True

    @classmethod
    def example(cls):
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "regex": ("^(?=.*[A-Z])(?=.*[a-z])(?=.*\\d).{8,}$"),
            "requirements": [
                {
                    "code": "uppercase",
                    "regex": "[A-Z]",
                    "message": "Al menos una mayúscula",
                },
                {
                    "code": "lowercase",
                    "regex": "[a-z]",
                    "message": "Al menos una minúscula",
                },
                {
                    "code": "number",
                    "regex": "\\d",
                    "message": "Al menos un número",
                },
                {
                    "code": "min_length",
                    "regex": "^.{8,}$",
                    "message": "Mínimo 8 caracteres",
                },
            ],
        }
