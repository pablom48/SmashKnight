"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import pyxel
from Clases.Arena import Arena, rect_intersecta
from Clases.Hornet import Hornet
from Clases.Knight import Knight
from Constants.ConstantsH import (
    ALTO_HUD,
    ALTO_VENTANA,
    ANCHO_VENTANA,
    COLOR_COOLDOWN_CARGA,
    COLOR_COOLDOWN_LISTO,
    COLOR_FONDO,
    COLOR_HUD_FONDO,
    COLOR_TEXTO,
    COLOR_VIDA_FONDO,
    COLOR_VIDA_HORNET,
    COLOR_VIDA_KNIGHT,
    DURACION_PARTIDA_FRAMES,
    FPS,
    HUD_BARRA_ALTO,
    HUD_BARRA_ANCHO,
    HUD_BARRA_Y,
    HUD_FIN_Y_OFFSET,
    HUD_GADGET_Y,
    HUD_MARGEN_X,
    HUD_RELOJ_Y,
    RUTA_ASSETS,
    TECLA_REINICIAR,
    TITULO_VENTANA,
    VIDA_MAX,
)


class Juego:
    """Bucle principal del combate entre el Caballero y Hornet."""

    def __init__(self):
        pyxel.init(ANCHO_VENTANA, ALTO_VENTANA, title=TITULO_VENTANA, fps=FPS)
        pyxel.load(RUTA_ASSETS)
        self.arena = Arena()
        self._reiniciar_combate()
        pyxel.run(self.update, self.draw)

    def _reiniciar_combate(self):
        self.knight = Knight()
        self.hornet = Hornet()
        self.proyectiles = []
        self.tiempo_restante = DURACION_PARTIDA_FRAMES
        self.ganador = None

    def update(self):
        """Actualiza un frame del juego mediante pasos cortos."""
        if self.ganador is not None:
            self._comprobar_reinicio()
            return
        self._actualizar_tiempo()
        self._actualizar_luchadores()
        self._actualizar_proyectiles()
        self._resolver_combate()
        self._comprobar_fin_combate()

    def _comprobar_reinicio(self):
        if pyxel.btnp(TECLA_REINICIAR):
            self._reiniciar_combate()

    def _actualizar_tiempo(self):
        if self.tiempo_restante > 0:
            self.tiempo_restante -= 1

    def _actualizar_luchadores(self):
        p_knight = self.knight.actualizar(self.arena, self.hornet)
        p_hornet = self.hornet.actualizar(self.arena, self.knight)
        if p_knight is not None:
            self.proyectiles.append(p_knight)
        if p_hornet is not None:
            self.proyectiles.append(p_hornet)

    def _actualizar_proyectiles(self):
        for proyectil in self.proyectiles:
            proyectil.actualizar(self.arena)
        self.proyectiles = [p for p in self.proyectiles if p.activo]

    def _resolver_combate(self):
        self._resolver_ataque_melee(self.knight, self.hornet)
        self._resolver_ataque_melee(self.hornet, self.knight)
        self._resolver_impactos_proyectiles()

    def _resolver_ataque_melee(self, atacante, defensor):
        caja = atacante.hitbox_ataque()
        if caja is None or atacante.ataque_impacto:
            return
        if not rect_intersecta(caja, defensor.hitbox):
            return
        dir_golpe = 1 if defensor.x >= atacante.x else -1
        if defensor.recibir_dano(atacante.dano_espada, dir_golpe):
            atacante.ataque_impacto = True
            atacante.aplicar_pogo()

    def _resolver_impactos_proyectiles(self):
        for proyectil in self.proyectiles:
            if proyectil.ya_impacto:
                continue
            objetivo = self.hornet if proyectil.dueno is self.knight else self.knight
            if rect_intersecta(proyectil.hitbox, objetivo.hitbox):
                if objetivo.recibir_dano(proyectil.dano, proyectil.direccion):
                    proyectil.al_impactar()

    def _comprobar_fin_combate(self):
        if not self.knight.esta_vivo and not self.hornet.esta_vivo:
            self.ganador = "EMPATE"
        elif not self.knight.esta_vivo:
            self.ganador = "GANA HORNET"
        elif not self.hornet.esta_vivo:
            self.ganador = "GANA KNIGHT"
        elif self.tiempo_restante == 0:
            self.ganador = self._ganador_por_tiempo()

    def _ganador_por_tiempo(self):
        if self.knight.vida > self.hornet.vida:
            return "TIEMPO: GANA KNIGHT"
        if self.hornet.vida > self.knight.vida:
            return "TIEMPO: GANA HORNET"
        return "TIEMPO: EMPATE"

    def draw(self):
        """Dibuja el escenario, luchadores, proyectiles y HUD."""
        pyxel.cls(COLOR_FONDO)
        self.arena.dibujar(ALTO_HUD)
        self._dibujar_entidades()
        self._dibujar_hud()
        if self.ganador is not None:
            self._dibujar_mensaje_fin()

    def _dibujar_entidades(self):
        self.knight.dibujar(ALTO_HUD)
        self.hornet.dibujar(ALTO_HUD)
        for proyectil in self.proyectiles:
            proyectil.dibujar(ALTO_HUD)

    def _dibujar_hud(self):
        pyxel.rect(0, 0, ANCHO_VENTANA, ALTO_HUD, COLOR_HUD_FONDO)
        self._dibujar_barra_vida(HUD_MARGEN_X, self.knight.vida, COLOR_VIDA_KNIGHT, False)
        x_der = ANCHO_VENTANA - HUD_MARGEN_X - HUD_BARRA_ANCHO
        self._dibujar_barra_vida(x_der, self.hornet.vida, COLOR_VIDA_HORNET, True)
        self._dibujar_reloj_central()
        self._dibujar_cooldowns_gadget()

    def _dibujar_barra_vida(self, x, vida, color, alinear_derecha):
        pyxel.rect(x, HUD_BARRA_Y, HUD_BARRA_ANCHO, HUD_BARRA_ALTO, COLOR_VIDA_FONDO)
        ancho_vida = int(HUD_BARRA_ANCHO * (vida / VIDA_MAX))
        x_relleno = x + (HUD_BARRA_ANCHO - ancho_vida) if alinear_derecha else x
        pyxel.rect(x_relleno, HUD_BARRA_Y, ancho_vida, HUD_BARRA_ALTO, color)
        pyxel.rectb(x, HUD_BARRA_Y, HUD_BARRA_ANCHO, HUD_BARRA_ALTO, COLOR_TEXTO)

    def _dibujar_reloj_central(self):
        segundos = (self.tiempo_restante + FPS - 1) // FPS
        texto = f"{segundos:03d}"
        x = (ANCHO_VENTANA - len(texto) * pyxel.FONT_WIDTH) // 2
        pyxel.text(x, HUD_RELOJ_Y, texto, COLOR_TEXTO)

    def _dibujar_cooldowns_gadget(self):
        texto_k, col_k = self._texto_gadget("ALMA", self.knight.segundos_gadget)
        texto_h, col_h = self._texto_gadget("SILK", self.hornet.segundos_gadget)
        pyxel.text(HUD_MARGEN_X, HUD_GADGET_Y, texto_k, col_k)
        x_h = ANCHO_VENTANA - HUD_MARGEN_X - len(texto_h) * pyxel.FONT_WIDTH
        pyxel.text(x_h, HUD_GADGET_Y, texto_h, col_h)

    def _texto_gadget(self, etiqueta, segundos):
        if segundos == 0:
            return f"{etiqueta}: OK", COLOR_COOLDOWN_LISTO
        return f"{etiqueta}: {segundos:02d}s", COLOR_COOLDOWN_CARGA

    def _dibujar_mensaje_fin(self):
        y_centro = ALTO_HUD + (ALTO_VENTANA - ALTO_HUD) // 2
        self._dibujar_texto_centrado(self.ganador, y_centro - HUD_FIN_Y_OFFSET)
        self._dibujar_texto_centrado("PULSA R PARA REINICIAR", y_centro)

    def _dibujar_texto_centrado(self, texto, y):
        x = (ANCHO_VENTANA - len(texto) * pyxel.FONT_WIDTH) // 2
        pyxel.text(x, y, texto, COLOR_TEXTO)
