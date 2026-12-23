"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import pyxel
from Constants.ConstantsH import (
    ALTO_PLATAFORMA,
    BANCO_SPRITES,
    CASILLA,
    COLOR_BORDE,
    COLOR_BORDE_LUZ,
    COLOR_PLATAFORMA,
    COLOR_PLATAFORMA_BORDE,
    COLOR_TRANSPARENTE,
    GRID_ARENA,
    SPRITES_ARENA,
    TILE_PLATAFORMA,
    TILE_VACIO,
    TILES_SOLIDOS,
)


def sprite_disponible(u, v):
    """Comprueba si la casilla (u, v) del banco de sprites tiene píxeles dibujados."""
    img = pyxel.images[BANCO_SPRITES]
    for dy in range(0, CASILLA, 2):
        for dx in range(0, CASILLA, 2):
            if img.pget(u + dx, v + dy) != COLOR_TRANSPARENTE:
                return True
    return False


def rect_intersecta(a, b):
    """Comprueba si dos rectángulos (x, y, w, h) se solapan."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


class Arena:
    """Gestiona el grid de la arena, sus colisiones y su dibujado."""

    def __init__(self):
        self.__grid = GRID_ARENA
        self.__colisiones = self._construir_colisiones()

    @property
    def colisiones(self):
        return self.__colisiones

    def _construir_colisiones(self):
        """Genera las cajas de colisión a partir del grid."""
        cajas = []
        for fila, linea in enumerate(self.__grid):
            for col, tile in enumerate(linea):
                caja = self._caja_de_tile(col, fila, tile)
                if caja is not None:
                    cajas.append(caja)
        return cajas

    def _caja_de_tile(self, col, fila, tile):
        """Devuelve el rectángulo (x, y, w, h) de una casilla sólida."""
        x = col * CASILLA
        y = fila * CASILLA
        if tile in TILES_SOLIDOS:
            return (x, y, CASILLA, CASILLA)
        if tile == TILE_PLATAFORMA:
            return (x, y, CASILLA, ALTO_PLATAFORMA)
        return None

    def colisiones_con(self, rect):
        """Devuelve las cajas sólidas que intersectan con rect."""
        return [caja for caja in self.__colisiones if rect_intersecta(rect, caja)]

    def hay_colision(self, rect):
        """Indica si rect intersecta con cualquier bloque de la arena."""
        return any(rect_intersecta(rect, caja) for caja in self.__colisiones)

    def dibujar(self, offset_y):
        """Dibuja todas las casillas sólidas del grid."""
        for fila, linea in enumerate(self.__grid):
            for col, tile in enumerate(linea):
                if tile != TILE_VACIO:
                    self._dibujar_tile(col * CASILLA, fila * CASILLA + offset_y, tile)

    def _dibujar_tile(self, x, y, tile):
        """Dibuja un tile usando su sprite si tiene contenido, o un bloque de respaldo."""
        coords = SPRITES_ARENA.get(tile)
        if coords is not None and sprite_disponible(coords[0], coords[1]):
            pyxel.blt(x, y, BANCO_SPRITES, coords[0], coords[1], CASILLA, CASILLA, COLOR_TRANSPARENTE)
            return
        self._dibujar_respaldo(x, y, tile)

    def _dibujar_respaldo(self, x, y, tile):
        """Dibuja un bloque limpio mientras no haya sprite guardado."""
        if tile in TILES_SOLIDOS:
            pyxel.rect(x, y, CASILLA, CASILLA, COLOR_BORDE)
            pyxel.rectb(x, y, CASILLA, CASILLA, COLOR_BORDE_LUZ)
        elif tile == TILE_PLATAFORMA:
            pyxel.rect(x, y, CASILLA, ALTO_PLATAFORMA, COLOR_PLATAFORMA)
            pyxel.line(x, y, x + CASILLA - 1, y, COLOR_PLATAFORMA_BORDE)
