"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
from Clases.Entrada import entrada_vacia
from Constants.ConstantsH import (
    ALCANCE_ATAQUE,
    ALCANCE_SILKSPEAR,
    ANCHO_LUCHADOR,
    CASILLA,
    FPS,
)

# Umbrales de comportamiento del bot (en píxeles / vida / frames)
DIST_ESPADA = ALCANCE_ATAQUE + ANCHO_LUCHADOR       # 32 px: rango de ataque cuerpo a cuerpo
DIST_PRUDENCIAL_MIN = 5 * CASILLA                   # 80 px: si rival tiene gadget, no acercarse más
DIST_PRUDENCIAL_MAX = 8 * CASILLA                   # 128 px: tampoco huir hasta el otro extremo
DIST_ESQUIVE_PROYECTIL = 4 * CASILLA                # 64 px: distancia para saltar un proyectil
MARGEN_ALTURA_ALINEADO = 14                         # px de margen vertical para disparar gadget
VIDA_CRITICA = 30
ULTIMO_MINUTO_FRAMES = 60 * FPS

# Coordenadas clave de las plataformas (según GRID_ARENA)
Y_PLATAFORMA_MEDIA = 6 * CASILLA                    # ~96 px (encima de fila 7)
Y_PLATAFORMA_ARRIBA = 3 * CASILLA                   # ~48 px (encima de fila 4)
X_PLAT_IZQ = 4.5 * CASILLA                          # centro plataforma media izq
X_PLAT_DER = 14.5 * CASILLA                         # centro plataforma media der
X_PLAT_CENTRO = 10 * CASILLA                        # centro plataforma superior


class StupiBot:
    """Bot heurístico sencillo para Knight (rol=1) o Hornet (rol=2)."""

    def __init__(self, rol: int):
        if rol not in (1, 2):
            raise ValueError("El rol debe ser 1 (Knight) o 2 (Hornet)")
        self.rol = rol
        self._mantener_salto = False

    def decidir(self, motor):
        """Lee el estado del motor y devuelve el diccionario de entrada para este frame."""
        yo, rival, proy_propios, proy_rivales = self._leer_estado(motor)
        entrada = entrada_vacia()

        # Si ya estamos en mitad de un salto, mantener pulsado hasta llegar al pico
        if self._mantener_salto and yo.vy < 0:
            entrada["saltar"] = True
        else:
            self._mantener_salto = False

        # 1. Prioridad máxima: esquivar proyectiles enemigos saltando
        if self._esquivar_proyectil(yo, proy_rivales, entrada):
            self._atacar(yo, rival, entrada)
            return entrada

        # 2. Último minuto: modo agresivo total (siempre a por el rival)
        if motor.tiempo_restante <= ULTIMO_MINUTO_FRAMES:
            self._modo_ultimo_minuto(yo, rival, entrada)
        # 3. Poca vida y sin habilidad: retirarse al piso de arriba
        elif yo.vida <= VIDA_CRITICA and yo.cooldown_gadget > 0:
            self._subir_piso_arriba(yo, entrada)
        # 4. Comportamiento normal: gestionar distancia según el gadget del rival
        else:
            self._mover_por_distancia(yo, rival, entrada)

        # 5. Siempre comprobar si puede atacar con espada o gadget
        self._atacar(yo, rival, entrada)
        return entrada

    def _leer_estado(self, motor):
        """Identifica quién soy, quién es el rival y separa proyectiles propios y rivales."""
        if self.rol == 1:
            yo, rival = motor.knight, motor.hornet
        else:
            yo, rival = motor.hornet, motor.knight

        proy_propios = [p for p in motor.proyectiles if p.dueno is yo]
        proy_rivales = [p for p in motor.proyectiles if p.dueno is rival]
        return yo, rival, proy_propios, proy_rivales

    def _esquivar_proyectil(self, yo, proy_rivales, entrada):
        """Salta si un proyectil rival viene hacia el bot a su misma altura."""
        for p in proy_rivales:
            dx = yo.x - p.x
            viene_hacia_mi = (p.direccion > 0 and 0 < dx < DIST_ESQUIVE_PROYECTIL) or (
                p.direccion < 0 and -DIST_ESQUIVE_PROYECTIL < dx < 0
            )
            misma_altura = abs(p.y - yo.y) < CASILLA + 6
            if viene_hacia_mi and misma_altura:
                if yo.en_suelo:
                    self._iniciar_salto(entrada)
                return True
        return False

    def _mover_por_distancia(self, yo, rival, entrada):
        """Se acerca si el rival gastó su habilidad; guarda distancia si la tiene lista."""
        dx = rival.x - yo.x
        dist_x = abs(dx)
        rival_tiene_gadget = rival.cooldown_gadget == 0

        if rival_tiene_gadget:
            # Si el rival puede lanzar habilidad, mantener distancia media
            if dist_x < DIST_PRUDENCIAL_MIN:
                self._mover_hacia(yo, yo.x - dx, entrada)  # alejarse
            elif dist_x > DIST_PRUDENCIAL_MAX:
                self._mover_hacia(yo, rival.x, entrada)    # acercarse un poco
        else:
            # Rival sin habilidad: ir a buscarle cuerpo a cuerpo (subiendo si está más alto)
            self._perseguir_rival(yo, rival, entrada, margen=DIST_ESPADA - 6)

    def _modo_ultimo_minuto(self, yo, rival, entrada):
        """En el último minuto presiona todo el rato sin retroceder."""
        self._perseguir_rival(yo, rival, entrada, margen=DIST_ESPADA - 8)

    def _perseguir_rival(self, yo, rival, entrada, margen):
        """Persigue al rival; si está en un piso superior, usa las plataformas para subir."""
        if rival.y < yo.y - CASILLA:
            self._subir_piso_arriba(yo, entrada, objetivo_y=rival.y)
            return
        if abs(rival.x - yo.x) > margen:
            self._mover_hacia(yo, rival.x, entrada)

    def _subir_piso_arriba(self, yo, entrada, objetivo_y=Y_PLATAFORMA_ARRIBA):
        """Sube piso a piso por los bordes de las plataformas hasta alcanzar objetivo_y."""
        if yo.y <= objetivo_y + 8:
            return

        en_zona_plat_media = (
            yo.y <= Y_PLATAFORMA_MEDIA + 4
            and (40 <= yo.x <= 108 or 200 <= yo.x <= 268)
        )

        # Nivel suelo -> subir a la plataforma intermedia más cercana
        if not en_zona_plat_media and yo.y > Y_PLATAFORMA_ARRIBA + 8:
            plat_izq = abs(yo.x - X_PLAT_IZQ) < abs(yo.x - X_PLAT_DER)
            centro_plat = X_PLAT_IZQ if plat_izq else X_PLAT_DER
            # Punto de salto pegado al borde exterior (sin solapar por debajo)
            if plat_izq:
                punto_salto = 113 if yo.x >= centro_plat else 31
            else:
                punto_salto = 191 if yo.x <= centro_plat else 273

            if not yo.en_suelo:
                # En cuanto los pies superan la plataforma (y <= 96), entrar encima
                if yo.y <= Y_PLATAFORMA_MEDIA:
                    self._mover_hacia(yo, centro_plat, entrada)
            elif abs(yo.x - punto_salto) <= 4:
                self._iniciar_salto(entrada)
            else:
                self._mover_hacia(yo, punto_salto, entrada)
        else:
            # Nivel intermedio -> saltar desde el borde interior hacia la plataforma superior
            punto_salto = 95 if yo.x < X_PLAT_CENTRO else 209
            if not yo.en_suelo:
                if yo.y <= Y_PLATAFORMA_ARRIBA:
                    self._mover_hacia(yo, X_PLAT_CENTRO, entrada)
            elif abs(yo.x - punto_salto) <= 4:
                self._iniciar_salto(entrada)
            else:
                self._mover_hacia(yo, punto_salto, entrada)

    def _atacar(self, yo, rival, entrada):
        """Ataca con espada si está cerca, o lanza gadget si está alineado y cargado."""
        dx = rival.x - yo.x
        dy = rival.y - yo.y
        mirando_al_rival = (dx >= 0 and yo.direccion > 0) or (dx < 0 and yo.direccion < 0)

        # 1. Gadget si está cargado y alineado horizontalmente
        if yo.cooldown_gadget == 0 and abs(dy) <= MARGEN_ALTURA_ALINEADO and mirando_al_rival:
            # Hornet solo lanza Silkspear si está dentro de su alcance (~64 px + margen)
            en_alcance = True if self.rol == 1 else abs(dx) <= ALCANCE_SILKSPEAR + CASILLA
            if en_alcance:
                entrada["gadget"] = True
                return

        # 2. Ataque cuerpo a cuerpo si está cerca
        if abs(dx) <= DIST_ESPADA and abs(dy) <= DIST_ESPADA:
            if dy < -CASILLA // 2:
                entrada["arriba"] = True
            elif dy > CASILLA // 2 and not yo.en_suelo:
                entrada["abajo"] = True
            elif not mirando_al_rival:
                # Girarse hacia el rival antes de golpear
                self._mover_hacia(yo, rival.x, entrada)
            entrada["atacar"] = True

    def _mover_hacia(self, yo, objetivo_x, entrada):
        if objetivo_x < yo.x - 2:
            entrada["izq"] = True
        elif objetivo_x > yo.x + 2:
            entrada["der"] = True

    def _iniciar_salto(self, entrada):
        entrada["saltar"] = True
        entrada["saltar_nuevo"] = True
        self._mantener_salto = True