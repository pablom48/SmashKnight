"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import os
import pyxel

# === VENTANA Y RELOJ ===
FPS = 30
CASILLA = 16
COLUMNAS_ARENA = 20
FILAS_ARENA = 11          # 9 casillas jugables + 1 techo + 1 suelo
ALTO_HUD = 20

ANCHO_ARENA = COLUMNAS_ARENA * CASILLA     # 320 px
ALTO_ARENA = FILAS_ARENA * CASILLA         # 176 px
ANCHO_VENTANA = ANCHO_ARENA                # 320 px
ALTO_VENTANA = ALTO_ARENA + ALTO_HUD       # 196 px
TITULO_VENTANA = "SmashKnight"
RUTA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_ASSETS = os.path.join(RUTA_BASE, "Pyxel", "assets.pyxres")

# === TEMPORIZADOR DE PARTIDA ===
DURACION_PARTIDA_SEG = 180
DURACION_PARTIDA_FRAMES = DURACION_PARTIDA_SEG * FPS

# === TIPOS DE CASILLA EN LA ARENA ===
TILE_VACIO = "."
TILE_PARED = "#"
TILE_TECHO = "T"
TILE_SUELO = "_"
TILE_PUERTA = "D"
TILE_PLATAFORMA = "="
TILES_SOLIDOS = (TILE_PARED, TILE_TECHO, TILE_SUELO, TILE_PUERTA)

# Colisión de plataformas: solo la mitad superior de la casilla
ALTO_PLATAFORMA = CASILLA // 2             # 8 px

# Grid de la arena: 20 columnas x 11 filas (9 jugables)
# Fila 0 es techo (T), fila 10 es suelo (_), columnas 0 y 19 son paredes (#) con una puerta (D).
# Plataformas intermedias (=) en fila 7 (a 3 casillas del suelo, fila 10).
# Plataforma superior (=) en fila 4 (a 6 casillas del suelo, 3 sobre las intermedias).
GRID_ARENA = [
    "TTTTTTTTTTTTTTTTTTTT",  # Fila 0: Techo
    "#..................#",  # Fila 1
    "#..................#",  # Fila 2
    "#..................#",  # Fila 3
    "#......======......#",  # Fila 4: Plataforma superior (6 casillas de ancho)
    "#..................#",  # Fila 5
    "#..................#",  # Fila 6
    "#..====......====..#",  # Fila 7: Dos plataformas intermedias (4 casillas c/u)
    "#..................#",  # Fila 8
    "D..................#",  # Fila 9: Puerta única en la pared izquierda
    "____________________",  # Fila 10: Suelo
]

# === POSICIONES INICIALES (en píxeles relativos a la arena) ===
# Fila 9 (justo sobre el suelo en fila 10), en columnas despejadas junto a las plataformas
POS_INICIAL_K = (2 * CASILLA, 9 * CASILLA)
POS_INICIAL_H = (17 * CASILLA, 9 * CASILLA)

# === FÍSICA GENERAL (30 FPS) ===
GRAVEDAD = 1.0
GRAVEDAD_SALTO_MANTENIDO = 0.5
FACTOR_CORTE_SALTO = 0.55
VEL_CAIDA_MAX = 8.0
EMPUJE_GOLPE_X = 4.0
EMPUJE_GOLPE_Y = -2.5
FRICCION_EMPUJE = 0.75
UMBRAL_VEL_MINIMA = 0.2
IMPULSO_POGO = -5.5

# === ESTADÍSTICAS COMUNES DE LUCHADORES ===
VIDA_MAX = 300
DANO_ESPADA = 10
ANCHO_LUCHADOR = 16
ALTO_LUCHADOR = 16

# Ataque cuerpo a cuerpo
DURACION_ATAQUE_FRAMES = 4
COOLDOWN_ATAQUE_FRAMES = 18                # 0.6 s entre ataques a 30 FPS
ALCANCE_ATAQUE = 16
GROSOR_ATAQUE = 12
FRAMES_INVULN_GOLPE = 10

# Dash y gadgets
COOLDOWN_DASH_FRAMES = 30                  # 1 segundo
COOLDOWN_GADGET_SEG = 20
COOLDOWN_GADGET_FRAMES = COOLDOWN_GADGET_SEG * FPS  # 600 frames

# === ESTADÍSTICAS DEL CABALLERO ===
VEL_KNIGHT = 3.0
VEL_SALTO_KNIGHT = -7.5                    # Altura máx 52.5 px (justo > 48 px = 3 casillas)
DASH_DISTANCIA_KNIGHT = int(2.5 * CASILLA) # 40 px
DASH_FRAMES_KNIGHT = 5                     # 8 px/frame * 5 = 40 px
DASH_VEL_KNIGHT = DASH_DISTANCIA_KNIGHT / DASH_FRAMES_KNIGHT
DASH_INMUNE_KNIGHT = True

# Gadget Caballero: Disparo de Alma
DANO_ALMA = 20
VEL_ALMA = 5.0
ALCANCE_ALMA = 6 * CASILLA                 # 96 px
ANCHO_ALMA = 14
ALTO_ALMA = 10

# === ESTADÍSTICAS DE HORNET ===
DANO_ESPADA_HORNET = DANO_ESPADA + 5       # 15 de daño cuerpo a cuerpo
VEL_HORNET = 3.6
VEL_SALTO_HORNET = -8.0                    # Altura máx 60.0 px (un pelín más que el Caballero)
DASH_DISTANCIA_HORNET = 2 * CASILLA        # 32 px
DASH_FRAMES_HORNET = 4                     # 8 px/frame * 4 = 32 px
DASH_VEL_HORNET = DASH_DISTANCIA_HORNET / DASH_FRAMES_HORNET
DASH_INMUNE_HORNET = False

# Gadget Hornet: Silkspear (más rápido, más fino, alcance ~4 casillas)
DANO_SILKSPEAR = 20
VEL_SILKSPEAR = 10.0
ALCANCE_SILKSPEAR = 4 * CASILLA            # 64 px
ANCHO_SILKSPEAR = 16
ALTO_SILKSPEAR = 4

# === CONTROLES ===
CONTROLES_KNIGHT = {
    "izq": pyxel.KEY_A,
    "der": pyxel.KEY_D,
    "arriba": pyxel.KEY_W,
    "abajo": pyxel.KEY_S,
    "saltar": pyxel.KEY_SPACE,
    "atacar": pyxel.KEY_F,
    "dash": pyxel.KEY_G,
    "gadget": pyxel.KEY_H,
}

CONTROLES_HORNET = {
    "izq": pyxel.KEY_LEFT,
    "der": pyxel.KEY_RIGHT,
    "arriba": pyxel.KEY_UP,
    "abajo": pyxel.KEY_DOWN,
    "saltar": pyxel.KEY_M,
    "atacar": pyxel.KEY_J,
    "dash": pyxel.KEY_K,
    "gadget": pyxel.KEY_L,
}

TECLA_REINICIAR = pyxel.KEY_R

# === PALETA DE COLORES (índices en assets.pyxpal) ===
COLOR_TRANSPARENTE = 0
COLOR_FONDO = 1
COLOR_HUD_FONDO = 2
COLOR_BORDE = 4
COLOR_BORDE_LUZ = 6
COLOR_PLATAFORMA = 5
COLOR_PLATAFORMA_BORDE = 8
COLOR_TEXTO = 12
COLOR_VIDA_FONDO = 3
COLOR_VIDA_KNIGHT = 39
COLOR_VIDA_HORNET = 21
COLOR_COOLDOWN_LISTO = 60
COLOR_COOLDOWN_CARGA = 15
COLOR_CORTE_KNIGHT = 11
COLOR_CORTE_HORNET = 23
COLOR_ALMA_EXT = 39
COLOR_ALMA_INT = 12
COLOR_SILK_HILO = 12
COLOR_SILK_AGUJA = 10
COLOR_DASH_SOMBRA = 47

# === HUD (posiciones y dimensiones) ===
HUD_MARGEN_X = 6
HUD_BARRA_Y = 3
HUD_BARRA_ANCHO = 96
HUD_BARRA_ALTO = 6
HUD_GADGET_Y = 12
HUD_RELOJ_Y = 4
HUD_FIN_Y_OFFSET = 18

# === SPRITES EN IMAGE 0 (coordenadas u, v en assets.pyxres) ===
BANCO_SPRITES = 0
ANGULO_SIN_ROTACION = 0
ANGULO_CORTE_ARRIBA = 270
ANGULO_CORTE_ABAJO = 90

SPRITES_KNIGHT = {
    "idle": (0, 0),
    "izq": (16, 0),
    "der": (32, 0),
    "dash_der": (0, 32),
    "dash_izq": (16, 32),
    "corte_izq": (16, 80),
    "corte_der": (32, 80),
}

SPRITES_HORNET = {
    "idle": (0, 16),
    "izq": (16, 16),
    "der": (32, 16),
    "dash_izq": (32, 32),
    "dash_der": (48, 32),
    "corte_der": (0, 96),
    "corte_izq": (16, 96),
}

SPRITES_PROYECTILES = {
    "alma_der": (0, 64),
    "alma_izq": (16, 64),
    "aguja_izq": (32, 64),
    "aguja_der": (48, 64),
}

SPRITES_ARENA = {
    TILE_PLATAFORMA: (0, 48),
    TILE_SUELO: (16, 48),
    TILE_PUERTA: (32, 48),
    TILE_PARED: (48, 48),
    TILE_TECHO: (0, 80),
}
