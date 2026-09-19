from typing import Any
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.configuration.loader import settings

from app.objects.item_menu.model import ItemMenuModel
from app.objects.references.tipo_item_menu.model import TipoItemMenuModel
from app.objects.config_perfil.model import ConfigPerfilModel


@dataclass
class MenuItemRow:
    item: ItemMenuModel
    tipo: TipoItemMenuModel

    def is_group(self) -> bool:
        return (
            self.item.id_padre is None and self.tipo.nom == settings.MENU_GRUPO_NOMBRE
        )

    def is_router(self) -> bool:
        return self.tipo.nom == settings.MENU_ROUTER_NOMBRE

    def is_separator(self) -> bool:
        return self.tipo.nom == settings.MENU_SEPARADOR_NOMBRE


def limpiar_separadores(lista: list[dict[str, Any]]) -> list[dict[str, Any]]:

    resultado = []
    separador_anterior = False

    for item in lista:

        if item["tipo"] == settings.MENU_SEPARADOR_NOMBRE:

            if separador_anterior or not resultado:
                continue

            separador_anterior = True
            resultado.append(item)

        else:
            separador_anterior = False
            resultado.append(item)

    if resultado and resultado[-1]["tipo"] == settings.MENU_SEPARADOR_NOMBRE:
        resultado.pop()

    return resultado


async def obtener_permisos_menu(
    session: AsyncSession,
    id_perfil: int,
    items: list[MenuItemRow],
) -> tuple[set[int], set[int]]:

    # Perfil administrador informático seedGen ve todo
    if id_perfil == settings.SEEDGEN_ADMIN_PROFILE_ID:
        return (
            {row.item.id_item_menu for row in items},
            set(),
        )

    stmt_config = select(ConfigPerfilModel).where(
        ConfigPerfilModel.id_perfil == id_perfil
    )

    result = await session.execute(stmt_config)
    config_perfil = result.scalars().all()

    permitidos = {c.id_item_menu for c in config_perfil}

    ocultos = {
        c.id_item_menu
        for c in config_perfil
        if c.cod_tipo_config_item_menu == settings.MENU_CONFIG_OCULTO
    }

    return permitidos, ocultos


async def construir_menu_usuario(
    session: AsyncSession,
    id_perfil: int,
) -> dict[str, Any]:

    # Obtener todos los ítems activos
    stmt_items = (
        select(ItemMenuModel, TipoItemMenuModel)
        .join(
            TipoItemMenuModel,
            ItemMenuModel.cod_tipo_item_menu == TipoItemMenuModel.cod_tipo_item_menu,
        )
        .where(ItemMenuModel.activo == True)
        .order_by(ItemMenuModel.id_item_menu)
    )

    result = await session.execute(stmt_items)
    # Armamos lista de filas ya recuperadas
    rows: list[MenuItemRow] = [MenuItemRow(item, tipo) for item, tipo in result.all()]

    # Resolver permisos efectivos del perfil
    permitidos, ocultos = await obtener_permisos_menu(
        session=session,
        id_perfil=id_perfil,
        items=rows,
    )

    # Separar grupos e hijos
    grupos = []
    hijos_por_grupo = {}

    for row in rows:

        if row.is_group():
            grupos.append(row.item)

        elif row.item.id_padre is not None:
            hijos_por_grupo.setdefault(
                row.item.id_padre,
                [],
            ).append(row)

    # Construir menú final
    menu = []

    for grupo in grupos:

        if grupo.id_item_menu not in permitidos:
            continue

        hijos = hijos_por_grupo.get(grupo.id_item_menu, [])
        items_menu = []

        for row in hijos:
            h = row.item
            tipo_h = row.tipo

            if h.id_item_menu not in permitidos:
                continue

            if h.id_item_menu in ocultos:
                continue

            if tipo_h.nom == settings.MENU_SEPARADOR_NOMBRE:

                items_menu.append(
                    {
                        "tipo": settings.MENU_SEPARADOR_NOMBRE,
                    }
                )

            elif tipo_h.nom == settings.MENU_ROUTER_NOMBRE:

                items_menu.append(
                    {
                        "tipo": settings.MENU_ROUTER_NOMBRE,
                        "nom": h.nom,
                        "url": h.url,
                    }
                )

        items_menu = limpiar_separadores(items_menu)

        if not items_menu:
            continue

        menu.append(
            {
                "nom": grupo.nom,
                "items": items_menu,
            }
        )

    return {
        "menu": menu,
    }
