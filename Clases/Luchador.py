"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import pyxel
from Clases.Arena import rect_intersecta, sprite_disponible
from Constants.ConstantsH import (
    ALCANCE_ATAQUE,
    ALTO_LUCHADOR,
    ANCHO_LUCHADOR,
    ANGULO_CORTE_ABAJO,
    ANGULO_CORTE_ARRIBA,
    ANGULO_SIN_ROTACION,
    BANCO_SPRITES,
    CASILLA,
    COLOR_TRANSPARENTE,
    COOLDOWN_ATAQUE_FRAMES,
    COOLDOWN_DASH_FRAMES,
    COOLDOWN_GADGET_FRAMES,
    DANO_ESPADA,
    DURACION_ATAQUE_FRAMES,
    EMPUJE_GOLPE_X,
    EMPUJE_GOLPE_Y,
    FACTOR_CORTE_SALTO,
    FPS,
    FRAMES_INVULN_GOLPE,
    FRICCION_EMPUJE,
    GRAVEDAD,
    GRAVEDAD_SALTO_MANTENIDO,
    GROSOR_ATAQUE,
    IMPULSO_POGO,
    UMBRAL_VEL_MINIMA,
    VEL_CAIDA_MAX,
    VIDA_MAX,
)


class Luchador:
    """Clase base con la lógica común de movimiento, salto, dash, ataque y vida."""

    def __init__(self, nombre, pos_inicial, direccion, controles, sprites,
                 velocidad, vel_salto, dash_vel, dash_frames, dash_inmune,
                 color_corte, color_respaldo):
        self.nombre = nombre
        self.x = float(pos_inicial[0])
        self.y = float(pos_inicial[1])
        self.vx = 0.0
        self.vy = 0.0
        self.empuje_x = 0.0
        self.direccion = direccion
        self.controles = controles
        self.sprites = sprites
        self.velocidad = velocidad
        self.vel_salto = vel_salto
        self.dash_vel = dash_vel
        self.dash_duracion = dash_frames
        self.dash_inmune = dash_inmune
        self.color_corte = color_corte
        self.color_respaldo = color_respaldo

        self.vida = VIDA_MAX
        self.dano_espada = DANO_ESPADA
        self.en_suelo = False
        self.saltando = False
        self.dash_frames = 0
        self.dash_dir = direccion
        self.cooldown_dash = 0
        self.ataque_frames = 0
        self.ataque_dir = "der"
        self.ataque_impacto = False
        self.cooldown_ataque = 0
        self.cooldown_gadget = 0
        self.frames_invuln = 0

    @property
    def hitbox(self):
        return (self.x, self.y, ANCHO_LUCHADOR, ALTO_LUCHADOR)

    @property
    def esta_vivo(self):
        return self.vida > 0

    @property
    def es_invulnerable(self):
        return self.frames_invuln > 0 or (self.dash_frames > 0 and self.dash_inmune)

    @property
    def segundos_gadget(self):
        return (self.cooldown_gadget + FPS - 1) // FPS

    def actualizar(self, arena, rival):
        """Actualiza un frame completo del luchador y devuelve un proyectil si lo lanza."""
        self._actualizar_temporizadores()
        self._procesar_dash()
        self._procesar_ataque()
        proyectil = self._procesar_gadget()
        self._actualizar_fisica(arena, rival)
        return proyectil

    def _actualizar_temporizadores(self):
        if self.cooldown_dash > 0:
            self.cooldown_dash -= 1
        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1
        if self.cooldown_gadget > 0:
            self.cooldown_gadget -= 1
        if self.frames_invuln > 0:
            self.frames_invuln -= 1
        if self.ataque_frames > 0:
            self.ataque_frames -= 1

    def _procesar_dash(self):
        if self.dash_frames > 0:
            self.dash_frames -= 1
            return
        if self.cooldown_dash == 0 and pyxel.btnp(self.controles["dash"]):
            self.dash_frames = self.dash_duracion
            self.dash_dir = self.direccion
            self.cooldown_dash = COOLDOWN_DASH_FRAMES
            self.vy = 0.0
            self.saltando = False

    def _procesar_ataque(self):
        if self.cooldown_ataque > 0 or self.dash_frames > 0:
            return
        if pyxel.btnp(self.controles["atacar"]):
            self.ataque_dir = self._direccion_ataque()
            self.ataque_frames = DURACION_ATAQUE_FRAMES
            self.ataque_impacto = False
            self.cooldown_ataque = COOLDOWN_ATAQUE_FRAMES

    def _direccion_ataque(self):
        if pyxel.btn(self.controles["arriba"]):
            return "arriba"
        if pyxel.btn(self.controles["abajo"]):
            return "abajo"
        return "der" if self.direccion > 0 else "izq"

    def _procesar_gadget(self):
        if self.cooldown_gadget > 0 or self.dash_frames > 0:
            return None
        if pyxel.btnp(self.controles["gadget"]):
            self.cooldown_gadget = COOLDOWN_GADGET_FRAMES
            return self.crear_gadget()
        return None

    def crear_gadget(self):
        raise NotImplementedError

    def _actualizar_fisica(self, arena, rival):
        if self.dash_frames > 0:
            self._mover_horizontal(self.dash_dir * self.dash_vel, arena, rival)
            return
        self._leer_movimiento_horizontal()
        self._mover_horizontal(self.vx, arena, rival)
        self._procesar_salto()
        self._aplicar_gravedad()
        self._mover_vertical(arena)

    def _leer_movimiento_horizontal(self):
        dx = 0
        if pyxel.btn(self.controles["izq"]):
            dx -= 1
        if pyxel.btn(self.controles["der"]):
            dx += 1
        if dx != 0:
            self.direccion = dx
        self.vx = dx * self.velocidad + self.empuje_x
        self.empuje_x *= FRICCION_EMPUJE
        if abs(self.empuje_x) < UMBRAL_VEL_MINIMA:
            self.empuje_x = 0.0

    def _mover_horizontal(self, dx, arena, rival):
        self.x += dx
        for bx, _, bw, _ in arena.colisiones_con(self.hitbox):
            self._resolver_colision_x(dx, bx, bw)
        if self._debe_bloquear_con_rival() and rect_intersecta(self.hitbox, rival.hitbox):
            self._resolver_colision_x(dx, rival.x, ANCHO_LUCHADOR)
            self.dash_frames = 0

    def _debe_bloquear_con_rival(self):
        """El dash de Hornet no atraviesa al rival; el del Caballero sí."""
        return self.dash_frames > 0 and not self.dash_inmune

    def _resolver_colision_x(self, dx, bx, bw):
        if dx > 0:
            self.x = bx - ANCHO_LUCHADOR
        elif dx < 0:
            self.x = bx + bw

    def _procesar_salto(self):
        if self.en_suelo and pyxel.btnp(self.controles["saltar"]):
            self.vy = self.vel_salto
            self.en_suelo = False
            self.saltando = True
        elif self.saltando and self.vy < 0 and not pyxel.btn(self.controles["saltar"]):
            self.vy *= FACTOR_CORTE_SALTO
            self.saltando = False

    def _aplicar_gravedad(self):
        manteniendo = self.saltando and self.vy < 0 and pyxel.btn(self.controles["saltar"])
        g = GRAVEDAD_SALTO_MANTENIDO if manteniendo else GRAVEDAD
        self.vy = min(self.vy + g, VEL_CAIDA_MAX)
        if self.vy >= 0:
            self.saltando = False

    def _mover_vertical(self, arena):
        self.y += self.vy
        self.en_suelo = False
        for _, by, _, bh in arena.colisiones_con(self.hitbox):
            if self.vy > 0:
                self.y = by - ALTO_LUCHADOR
                self.vy = 0.0
                self.en_suelo = True
            elif self.vy < 0:
                self.y = by + bh
                self.vy = 0.0
                self.saltando = False

    def hitbox_ataque(self):
        """Devuelve el rectángulo del espadazo activo o None."""
        if self.ataque_frames <= 0:
            return None
        return self._calcular_caja_ataque()

    def _calcular_caja_ataque(self):
        cx = self.x + (ANCHO_LUCHADOR - GROSOR_ATAQUE) // 2
        cy = self.y + (ALTO_LUCHADOR - GROSOR_ATAQUE) // 2
        if self.ataque_dir == "der":
            return (self.x + ANCHO_LUCHADOR, cy, ALCANCE_ATAQUE, GROSOR_ATAQUE)
        if self.ataque_dir == "izq":
            return (self.x - ALCANCE_ATAQUE, cy, ALCANCE_ATAQUE, GROSOR_ATAQUE)
        if self.ataque_dir == "arriba":
            return (cx, self.y - ALCANCE_ATAQUE, GROSOR_ATAQUE, ALCANCE_ATAQUE)
        return (cx, self.y + ALTO_LUCHADOR, GROSOR_ATAQUE, ALCANCE_ATAQUE)

    def aplicar_pogo(self):
        """Impulsa hacia arriba al acertar un ataque hacia abajo en el aire."""
        if self.ataque_dir == "abajo" and not self.en_suelo:
            self.vy = IMPULSO_POGO
            self.saltando = False

    def recibir_dano(self, cantidad, direccion_golpe):
        """Aplica daño, empuje e invulnerabilidad breve si no es inmune."""
        if self.es_invulnerable or not self.esta_vivo:
            return False
        self.vida = max(0, self.vida - cantidad)
        self.frames_invuln = FRAMES_INVULN_GOLPE
        self.empuje_x = direccion_golpe * EMPUJE_GOLPE_X
        self.vy = EMPUJE_GOLPE_Y
        return True

    def dibujar(self, offset_y):
        """Dibuja el sprite del luchador y su corte de espada si está atacando."""
        if self.frames_invuln > 0 and (self.frames_invuln // 2) % 2 == 1:
            self._dibujar_ataque(offset_y)
            return
        self._dibujar_cuerpo(int(self.x), int(self.y) + offset_y)
        self._dibujar_ataque(offset_y)

    def _dibujar_cuerpo(self, x, y):
        u, v = self._coords_sprite_actual()
        if sprite_disponible(u, v):
            pyxel.blt(x, y, BANCO_SPRITES, u, v, CASILLA, CASILLA, COLOR_TRANSPARENTE)
        else:
            pyxel.rect(x + 2, y, CASILLA - 4, CASILLA, self.color_respaldo)

    def _coords_sprite_actual(self):
        if self.dash_frames > 0:
            return self.sprites["dash_der"] if self.dash_dir > 0 else self.sprites["dash_izq"]
        if abs(self.vx) < UMBRAL_VEL_MINIMA and self.en_suelo:
            return self.sprites["idle"]
        return self.sprites["der"] if self.direccion > 0 else self.sprites["izq"]

    def _dibujar_ataque(self, offset_y):
        caja = self.hitbox_ataque()
        if caja is None:
            return
        u, v, angulo = self._sprite_ataque()
        x, y, w, h = caja
        if sprite_disponible(u, v):
            dx = int(x + (w - CASILLA) // 2)
            dy = int(y + (h - CASILLA) // 2) + offset_y
            pyxel.blt(dx, dy, BANCO_SPRITES, u, v, CASILLA, CASILLA, COLOR_TRANSPARENTE, rotate=angulo)
            return
        pyxel.rectb(int(x), int(y) + offset_y, int(w), int(h), self.color_corte)
        pyxel.rect(int(x) + 2, int(y) + offset_y + 2, int(w) - 4, int(h) - 4, self.color_corte)

    def _sprite_ataque(self):
        if self.ataque_dir == "izq":
            u, v = self.sprites["corte_izq"]
            return u, v, ANGULO_SIN_ROTACION
        u, v = self.sprites["corte_der"]
        if self.ataque_dir == "arriba":
            return u, v, ANGULO_CORTE_ARRIBA
        if self.ataque_dir == "abajo":
            return u, v, ANGULO_CORTE_ABAJO
        return u, v, ANGULO_SIN_ROTACION
