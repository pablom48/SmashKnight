"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import pyxel
from Constants.ConstantsH import (
    ALCANCE_ALMA,
    ALCANCE_SILKSPEAR,
    ALTO_ALMA,
    ALTO_LUCHADOR,
    ALTO_SILKSPEAR,
    ANCHO_ALMA,
    ANCHO_LUCHADOR,
    ANCHO_SILKSPEAR,
    BANCO_SPRITES,
    CASILLA,
    COLOR_SILK_HILO,
    COLOR_TRANSPARENTE,
    DANO_ALMA,
    DANO_SILKSPEAR,
    SPRITES_PROYECTILES,
    VEL_ALMA,
    VEL_SILKSPEAR,
)


class Proyectil:
    """Clase base para los proyectiles de los gadgets."""

    def __init__(self, dueno, x, y, ancho, alto, direccion, velocidad, dano):
        self.dueno = dueno
        self.x = float(x)
        self.y = float(y)
        self.ancho = ancho
        self.alto = alto
        self.direccion = direccion
        self.velocidad = velocidad
        self.dano = dano
        self.activo = True
        self.ya_impacto = False

    @property
    def hitbox(self):
        return (self.x, self.y, self.ancho, self.alto)

    def actualizar(self, arena):
        """Avanza el proyectil y lo desactiva si choca con la arena."""
        self.x += self.direccion * self.velocidad
        if arena.hay_colision(self.hitbox):
            self.activo = False

    def al_impactar(self):
        """Reacción del proyectil al golpear a un rival."""
        self.ya_impacto = True
        self.activo = False

    def dibujar(self, offset_y):
        raise NotImplementedError


class DisparoAlma(Proyectil):
    """Disparo de alma del Caballero: alcance de 6 casillas, más lento y grueso."""

    def __init__(self, dueno):
        x = dueno.x + (ANCHO_LUCHADOR if dueno.direccion > 0 else -ANCHO_ALMA)
        y = dueno.y + (ALTO_LUCHADOR - ALTO_ALMA) // 2
        super().__init__(
            dueno=dueno,
            x=x,
            y=y,
            ancho=ANCHO_ALMA,
            alto=ALTO_ALMA,
            direccion=dueno.direccion,
            velocidad=VEL_ALMA,
            dano=DANO_ALMA,
        )
        self._distancia = 0.0

    def actualizar(self, arena):
        """Avanza hasta alcanzar ALCANCE_ALMA o chocar con la arena."""
        self.x += self.direccion * self.velocidad
        self._distancia += self.velocidad
        if self._distancia >= ALCANCE_ALMA or arena.hay_colision(self.hitbox):
            self.activo = False

    def dibujar(self, offset_y):
        clave = "alma_der" if self.direccion > 0 else "alma_izq"
        u, v = SPRITES_PROYECTILES[clave]
        dx = int(self.x + (self.ancho - CASILLA) // 2)
        dy = int(self.y + (self.alto - CASILLA) // 2) + offset_y
        pyxel.blt(dx, dy, BANCO_SPRITES, u, v, CASILLA, CASILLA, COLOR_TRANSPARENTE)


class Silkspear(Proyectil):
    """Lanzamiento de aguja con seda de Hornet: rápido, fino y de corto alcance."""

    def __init__(self, dueno):
        x = dueno.x + (ANCHO_LUCHADOR if dueno.direccion > 0 else -ANCHO_SILKSPEAR)
        y = dueno.y + (ALTO_LUCHADOR - ALTO_SILKSPEAR) // 2
        super().__init__(
            dueno=dueno,
            x=x,
            y=y,
            ancho=ANCHO_SILKSPEAR,
            alto=ALTO_SILKSPEAR,
            direccion=dueno.direccion,
            velocidad=VEL_SILKSPEAR,
            dano=DANO_SILKSPEAR,
        )
        self._distancia = 0.0
        self._volviendo = False

    def actualizar(self, arena):
        """Lanza la aguja hasta su alcance máximo y luego la recoge con seda."""
        if not self._volviendo:
            self._avanzar(arena)
        else:
            self._recoger()

    def _avanzar(self, arena):
        avance = min(self.velocidad, ALCANCE_SILKSPEAR - self._distancia)
        self.x += self.direccion * avance
        self._distancia += avance
        if self._distancia >= ALCANCE_SILKSPEAR or arena.hay_colision(self.hitbox):
            self._volviendo = True

    def _recoger(self):
        objetivo_x = self.dueno.x + ANCHO_LUCHADOR // 2
        objetivo_y = self.dueno.y + ALTO_LUCHADOR // 2 - self.alto // 2
        dx = objetivo_x - self.x
        if abs(dx) <= self.velocidad:
            self.activo = False
            return
        self.x += self.velocidad if dx > 0 else -self.velocidad
        self.y = objetivo_y

    def al_impactar(self):
        """Atraviesa/golpea una sola vez y vuelve hacia Hornet."""
        self.ya_impacto = True
        self._volviendo = True

    def dibujar(self, offset_y):
        x = int(self.x)
        y = int(self.y) + offset_y
        origen_x = int(self.dueno.x + ANCHO_LUCHADOR // 2)
        origen_y = int(self.dueno.y + ALTO_LUCHADOR // 2) + offset_y
        centro_y = y + self.alto // 2
        pyxel.line(origen_x, origen_y, x + self.ancho // 2, centro_y, COLOR_SILK_HILO)
        clave = "aguja_der" if self.direccion > 0 else "aguja_izq"
        u, v = SPRITES_PROYECTILES[clave]
        dy = int(self.y + (self.alto - CASILLA) // 2) + offset_y
        pyxel.blt(x, dy, BANCO_SPRITES, u, v, CASILLA, CASILLA, COLOR_TRANSPARENTE)
