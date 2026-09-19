from pydantic import BaseModel


class PolizaSchema(BaseModel):
    numero_poliza: str
    ramo: str
    producto: str
    fecha_inicio: str
    fecha_termino: str
