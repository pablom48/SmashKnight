"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
from Clases.Luchador import Luchador
from Clases.Proyectil import Silkspear
from Constants.ConstantsH import (
    COLOR_CORTE_HORNET,
    COLOR_VIDA_HORNET,
    CONTROLES_HORNET,
    DANO_ESPADA_HORNET,
    DASH_FRAMES_HORNET,
    DASH_INMUNE_HORNET,
    DASH_VEL_HORNET,
    POS_INICIAL_H,
    SPRITES_HORNET,
    VEL_HORNET,
    VEL_SALTO_HORNET,
)


class Hornet(Luchador):
    """Hornet: más veloz, salta un poco más, dash normal + Silkspear."""

    def __init__(self):
        super().__init__(
            nombre="HORNET",
            pos_inicial=POS_INICIAL_H,
            direccion=-1,
            controles=CONTROLES_HORNET,
            sprites=SPRITES_HORNET,
            velocidad=VEL_HORNET,
            vel_salto=VEL_SALTO_HORNET,
            dash_vel=DASH_VEL_HORNET,
            dash_frames=DASH_FRAMES_HORNET,
            dash_inmune=DASH_INMUNE_HORNET,
            color_corte=COLOR_CORTE_HORNET,
            color_respaldo=COLOR_VIDA_HORNET,
        )
        self.dano_espada = DANO_ESPADA_HORNET

    def crear_gadget(self):
        return Silkspear(self)
