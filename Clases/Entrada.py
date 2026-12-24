"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import pyxel


def entrada_vacia(**acciones):
    """Devuelve un diccionario de entrada de un frame con valores por defecto False."""
    entrada = {
        "izq": False,
        "der": False,
        "arriba": False,
        "abajo": False,
        "saltar": False,
        "saltar_nuevo": False,
        "atacar": False,
        "dash": False,
        "gadget": False,
    }
    entrada.update(acciones)
    return entrada


def entrada_desde_teclado(controles):
    """Construye el diccionario de entrada leyendo el teclado de Pyxel."""
    return {
        "izq": pyxel.btn(controles["izq"]),
        "der": pyxel.btn(controles["der"]),
        "arriba": pyxel.btn(controles["arriba"]),
        "abajo": pyxel.btn(controles["abajo"]),
        "saltar": pyxel.btn(controles["saltar"]),
        "saltar_nuevo": pyxel.btnp(controles["saltar"]),
        "atacar": pyxel.btnp(controles["atacar"]),
        "dash": pyxel.btnp(controles["dash"]),
        "gadget": pyxel.btnp(controles["gadget"]),
    }
