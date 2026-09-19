from app.core.transport.responses.seedgen_response import SeedGenResponse


class SistemaInfoResponse(SeedGenResponse):
    sistema: str
    versión: str
    ambiente: str
    conexión_bd: str
    estado_sistema: str
    estado_redis: str
    host: str | None = None
    detalle_conexion_bd: str | None = None
    sistema_operativo: str | None = None
    version_os: str | None = None
    release_os: str | None = None
    arquitectura: str | None = None
    procesador: str | None = None
    cpu_nucleos: int | None = None
    tiempo_activo_sistema: str | None = None  # Ej: "2 horas 5 minutos"
    tiempo_activo_sistema_segundos: float | None = None

    class Config:
        # Para que no muestre null en los opcionales si no tienen valor
        exclude_none = True

    @classmethod
    def example(cls):
        return {
            "cod_http": 200,
            "descrip_http": "HTTP_200_OK",
            "sistema": "seedGen API",
            "versión": "0.1.0",
            "ambiente": "producción",
            "conexión_bd": "OK",
            "estado_sistema": "Operativo",
            "estado_redis": "Operativo",
            "host": "Server",
            "detalle_conexion_bd": "OK",
            "sistema_operativo": "Sistema operativo",
            "version_os": "OS version",
            "release_os": "N",
            "arquitectura": "ARC",
            "procesador": "Proccessor",
            "cpu_nucleos": 16,
            "tiempo_activo_sistema": "2 minutos 31 segundos",
            "tiempo_activo_sistema_segundos": 151.91,
        }
