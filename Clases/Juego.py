"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import pyxel
from Clases.Entrada import entrada_desde_teclado
from Clases.MotorCombate import MotorCombate
from Clases.StupiBot import StupiBot
from RL.agente import AgenteRL, modelos_disponibles
from Constants.ConstantsH import (
    ALTO_HUD,
    ALTO_VENTANA,
    ANCHO_VENTANA,
    COLOR_BORDE,
    COLOR_COOLDOWN_CARGA,
    COLOR_COOLDOWN_LISTO,
    COLOR_FONDO,
    COLOR_HUD_FONDO,
    COLOR_TEXTO,
    COLOR_VIDA_FONDO,
    COLOR_VIDA_HORNET,
    COLOR_VIDA_KNIGHT,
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


def _construir_opciones(rol: int):
    """Devuelve las opciones de control disponibles para Knight (1) o Hornet (2)."""
    opciones = [("HUMANO", "humano", None), ("STUPIBOT", "stupibot", None)]
    for etiqueta, algo, ruta in modelos_disponibles(rol):
        opciones.append((etiqueta, algo, ruta))
    return opciones


class Juego:
    """Interfaz visual en Pyxel que envuelve a MotorCombate."""

    def __init__(self):
        pyxel.init(ANCHO_VENTANA, ALTO_VENTANA, title=TITULO_VENTANA, fps=FPS)
        pyxel.load(RUTA_ASSETS)
        self.motor = MotorCombate()
        self.estado = "menu"
        self.opciones_knight = _construir_opciones(1)
        self.opciones_hornet = _construir_opciones(2)
        self.idx_knight = 0  # Por defecto: HUMANO
        self.idx_hornet = 1  # Por defecto: STUPIBOT
        self.controlador_knight = None
        self.controlador_hornet = None
        pyxel.run(self.update, self.draw)

    def _crear_controlador(self, rol: int, opcion):
        _, tipo, ruta = opcion
        if tipo == "humano":
            return None
        if tipo == "stupibot":
            return StupiBot(rol)
        return AgenteRL(rol=rol, algoritmo=tipo, ruta_modelo=ruta)

    def _iniciar_combate(self):
        self.motor.reset()
        self.controlador_knight = self._crear_controlador(1, self.opciones_knight[self.idx_knight])
        self.controlador_hornet = self._crear_controlador(2, self.opciones_hornet[self.idx_hornet])
        self.estado = "jugando"

    def update(self):
        """Gestiona el menú de selección o avanza un frame del motor."""
        if self.estado == "menu":
            self._actualizar_menu()
            return
        if pyxel.btnp(pyxel.KEY_M):
            self.estado = "menu"
            return
        if self.motor.ganador is not None:
            self._comprobar_fin()
            return
        entrada_k = (
            self.controlador_knight.decidir(self.motor)
            if self.controlador_knight is not None
            else entrada_desde_teclado(self.motor.knight.controles)
        )
        entrada_h = (
            self.controlador_hornet.decidir(self.motor)
            if self.controlador_hornet is not None
            else entrada_desde_teclado(self.motor.hornet.controles)
        )
        self.motor.step(entrada_k, entrada_h)

    def _actualizar_menu(self):
        if pyxel.btnp(pyxel.KEY_A):
            self.idx_knight = (self.idx_knight - 1) % len(self.opciones_knight)
        elif pyxel.btnp(pyxel.KEY_D):
            self.idx_knight = (self.idx_knight + 1) % len(self.opciones_knight)

        if pyxel.btnp(pyxel.KEY_LEFT):
            self.idx_hornet = (self.idx_hornet - 1) % len(self.opciones_hornet)
        elif pyxel.btnp(pyxel.KEY_RIGHT):
            self.idx_hornet = (self.idx_hornet + 1) % len(self.opciones_hornet)

        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            self._iniciar_combate()

    def _comprobar_fin(self):
        if pyxel.btnp(TECLA_REINICIAR):
            self._iniciar_combate()

    def draw(self):
        """Dibuja el menú de selección o el combate completo."""
        pyxel.cls(COLOR_FONDO)
        if self.estado == "menu":
            self._dibujar_menu()
            return
        self.motor.arena.dibujar(ALTO_HUD)
        self._dibujar_entidades()
        self._dibujar_hud()
        if self.motor.ganador is not None:
            self._dibujar_mensaje_fin()

    def _dibujar_menu(self):
        self._dibujar_texto_centrado("SMASHKNIGHT", 24)
        self._dibujar_texto_centrado("SELECCIONA CONTROL DE CADA LUCHADOR", 40)

        # Panel Knight (izquierda)
        self._dibujar_panel_seleccion(
            x=24, y=64, ancho=124, alto=68,
            titulo="KNIGHT",
            color_borde=COLOR_VIDA_KNIGHT,
            modo=self.opciones_knight[self.idx_knight][0],
            teclas="A / D PARA CAMBIAR",
        )
        # Panel Hornet (derecha)
        self._dibujar_panel_seleccion(
            x=172, y=64, ancho=124, alto=68,
            titulo="HORNET",
            color_borde=COLOR_VIDA_HORNET,
            modo=self.opciones_hornet[self.idx_hornet][0],
            teclas="IZQ / DER PARA CAMBIAR",
        )

        self._dibujar_texto_centrado("PULSA ENTER PARA COMENZAR", 156)
        self._dibujar_texto_centrado("(M EN COMBATE PARA VOLVER AL MENU)", 170)

    def _dibujar_panel_seleccion(self, x, y, ancho, alto, titulo, color_borde, modo, teclas):
        pyxel.rect(x, y, ancho, alto, COLOR_HUD_FONDO)
        pyxel.rectb(x, y, ancho, alto, color_borde)
        self._dibujar_texto_en_caja(titulo, x, ancho, y + 10, color_borde)
        color_modo = COLOR_TEXTO if modo == "HUMANO" else COLOR_COOLDOWN_LISTO
        self._dibujar_texto_en_caja(f"< {modo} >", x, ancho, y + 30, color_modo)
        self._dibujar_texto_en_caja(teclas, x, ancho, y + 50, COLOR_BORDE)

    def _dibujar_texto_en_caja(self, texto, x_caja, ancho_caja, y, color):
        x = x_caja + (ancho_caja - len(texto) * pyxel.FONT_WIDTH) // 2
        pyxel.text(x, y, texto, color)

    def _dibujar_entidades(self):
        self.motor.knight.dibujar(ALTO_HUD)
        self.motor.hornet.dibujar(ALTO_HUD)
        for proyectil in self.motor.proyectiles:
            proyectil.dibujar(ALTO_HUD)

    def _dibujar_hud(self):
        pyxel.rect(0, 0, ANCHO_VENTANA, ALTO_HUD, COLOR_HUD_FONDO)
        self._dibujar_barra_vida(HUD_MARGEN_X, self.motor.knight.vida, COLOR_VIDA_KNIGHT, False)
        x_der = ANCHO_VENTANA - HUD_MARGEN_X - HUD_BARRA_ANCHO
        self._dibujar_barra_vida(x_der, self.motor.hornet.vida, COLOR_VIDA_HORNET, True)
        self._dibujar_reloj_central()
        self._dibujar_cooldowns_gadget()

    def _dibujar_barra_vida(self, x, vida, color, alinear_derecha):
        pyxel.rect(x, HUD_BARRA_Y, HUD_BARRA_ANCHO, HUD_BARRA_ALTO, COLOR_VIDA_FONDO)
        ancho_vida = int(HUD_BARRA_ANCHO * (vida / VIDA_MAX))
        x_relleno = x + (HUD_BARRA_ANCHO - ancho_vida) if alinear_derecha else x
        pyxel.rect(x_relleno, HUD_BARRA_Y, ancho_vida, HUD_BARRA_ALTO, color)
        pyxel.rectb(x, HUD_BARRA_Y, HUD_BARRA_ANCHO, HUD_BARRA_ALTO, COLOR_TEXTO)

    def _dibujar_reloj_central(self):
        segundos = (self.motor.tiempo_restante + FPS - 1) // FPS
        texto = f"{segundos:03d}"
        x = (ANCHO_VENTANA - len(texto) * pyxel.FONT_WIDTH) // 2
        pyxel.text(x, HUD_RELOJ_Y, texto, COLOR_TEXTO)

    def _dibujar_cooldowns_gadget(self):
        texto_k, col_k = self._texto_gadget("ALMA", self.motor.knight.segundos_gadget)
        texto_h, col_h = self._texto_gadget("SILK", self.motor.hornet.segundos_gadget)
        pyxel.text(HUD_MARGEN_X, HUD_GADGET_Y, texto_k, col_k)
        x_h = ANCHO_VENTANA - HUD_MARGEN_X - len(texto_h) * pyxel.FONT_WIDTH
        pyxel.text(x_h, HUD_GADGET_Y, texto_h, col_h)

    def _texto_gadget(self, etiqueta, segundos):
        if segundos == 0:
            return f"{etiqueta}: OK", COLOR_COOLDOWN_LISTO
        return f"{etiqueta}: {segundos:02d}s", COLOR_COOLDOWN_CARGA

    def _dibujar_mensaje_fin(self):
        y_centro = ALTO_HUD + (ALTO_VENTANA - ALTO_HUD) // 2
        self._dibujar_texto_centrado(self.motor.ganador, y_centro - HUD_FIN_Y_OFFSET)
        self._dibujar_texto_centrado("PULSA R PARA REINICIAR", y_centro)
        self._dibujar_texto_centrado("PULSA M PARA MENU", y_centro + 12)

    def _dibujar_texto_centrado(self, texto, y):
        x = (ANCHO_VENTANA - len(texto) * pyxel.FONT_WIDTH) // 2
        pyxel.text(x, y, texto, COLOR_TEXTO)
