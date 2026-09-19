class Cliente:
    def __init__(self, codigo_cliente: str, nombre: str, vigente: bool):
        self.codigo_cliente = codigo_cliente
        self.nombre = nombre
        self.vigente = vigente


async def get_cliente(codigo_cliente: str) -> Cliente | None:
    """
    Obtiene el cliente por su código.

    Args:
        codigo_cliente (str): Código del cliente.

    Returns:
        Cliente | None: Cliente si existe, None si no existe.
    """
    # Simulación de obtención de cliente desde la base de datos
    if codigo_cliente == "00000010179473":
        return Cliente(
            codigo_cliente=codigo_cliente, nombre="Héctor Zúñiga Luarte", vigente=True
        )
    if codigo_cliente == "00000010278008":
        return Cliente(
            codigo_cliente=codigo_cliente, nombre="Jéssica Moyz Plaza", vigente=False
        )
    return None


def esta_vigente(cliente: Cliente) -> bool:
    """
    Verifica si el cliente está vigente.

    Args:
        cliente (Cliente): Cliente a verificar.

    Returns:
        bool: True si el cliente está vigente, False en caso contrario.
    """
    return cliente.vigente


async def get_polizas_cliente(codigo_cliente: str) -> list:
    """
    Obtiene las pólizas del cliente por su código.

    Args:
        codigo_cliente (str): Código del cliente.

    Returns:
        list: Lista de pólizas del cliente.
    """
    # Simulación de obtención de pólizas desde la base de datos
    if codigo_cliente == "00000010179473":
        return [
            {
                "numero_poliza": "POL-00014587",
                "ramo": "Automóvil",
                "producto": "Cobertura Full",
                "fecha_inicio": "2026-01-01",
                "fecha_termino": "2027-01-01",
            },
            {
                "numero_poliza": "POL-00017854",
                "ramo": "Hogar",
                "producto": "Protección Integral",
                "fecha_inicio": "2025-10-15",
                "fecha_termino": "2026-10-15",
            },
        ]
    return []
