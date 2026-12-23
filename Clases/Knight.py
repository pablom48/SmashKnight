"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
from Clases.Luchador import Luchador
from Clases.Proyectil import DisparoAlma
from Constants.ConstantsH import (
    COLOR_CORTE_KNIGHT,
    COLOR_VIDA_KNIGHT,
    CONTROLES_KNIGHT,
    DASH_FRAMES_KNIGHT,
    DASH_INMUNE_KNIGHT,
    DASH_VEL_KNIGHT,
    POS_INICIAL_K,
    SPRITES_KNIGHT,
    VEL_KNIGHT,
    VEL_SALTO_KNIGHT,
)


class Knight(Luchador):
    """El Caballero: dash más largo e inmune que atraviesa + Disparo de Alma."""

    def __init__(self):
        super().__init__(
            nombre="KNIGHT",
            pos_inicial=POS_INICIAL_K,
            direccion=1,
            controles=CONTROLES_KNIGHT,
            sprites=SPRITES_KNIGHT,
            velocidad=VEL_KNIGHT,
            vel_salto=VEL_SALTO_KNIGHT,
            dash_vel=DASH_VEL_KNIGHT,
            dash_frames=DASH_FRAMES_KNIGHT,
            dash_inmune=DASH_INMUNE_KNIGHT,
            color_corte=COLOR_CORTE_KNIGHT,
            color_respaldo=COLOR_VIDA_KNIGHT,
        )

    def crear_gadget(self):
        return DisparoAlma(self)
