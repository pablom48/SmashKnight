"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
from Clases.Arena import Arena, rect_intersecta
from Clases.Hornet import Hornet
from Clases.Knight import Knight
from Constants.ConstantsH import DURACION_PARTIDA_FRAMES


class MotorCombate:
    """Lógica pura del combate sin dependencias de ventana ni teclado."""

    def __init__(self):
        self.arena = Arena()
        self.reset()

    def reset(self):
        """Reinicia luchadores, proyectiles, reloj y resultado."""
        self.knight = Knight()
        self.hornet = Hornet()
        self.proyectiles = []
        self.tiempo_restante = DURACION_PARTIDA_FRAMES
        self.ganador = None

    def step(self, entrada_knight, entrada_hornet):
        """Avanza 1 frame de simulación y devuelve un resumen del frame."""
        if self.ganador is not None:
            return self._resumen_frame(0, 0)
        vida_k_antes = self.knight.vida
        vida_h_antes = self.hornet.vida
        self._actualizar_tiempo()
        self._actualizar_luchadores(entrada_knight, entrada_hornet)
        self._actualizar_proyectiles()
        self._resolver_combate()
        self._comprobar_fin_combate()
        return self._resumen_frame(
            vida_k_antes - self.knight.vida,
            vida_h_antes - self.hornet.vida,
        )

    def _resumen_frame(self, dano_a_knight, dano_a_hornet):
        return {
            "dano_a_knight": dano_a_knight,
            "dano_a_hornet": dano_a_hornet,
            "terminado": self.ganador is not None,
            "ganador": self.ganador,
        }

    def _actualizar_tiempo(self):
        if self.tiempo_restante > 0:
            self.tiempo_restante -= 1

    def _actualizar_luchadores(self, entrada_knight, entrada_hornet):
        p_knight = self.knight.actualizar(self.arena, self.hornet, entrada_knight)
        p_hornet = self.hornet.actualizar(self.arena, self.knight, entrada_hornet)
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
