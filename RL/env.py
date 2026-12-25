"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
from Clases.Hornet import Hornet
from Clases.Knight import Knight
from Clases.MotorCombate import MotorCombate
from Clases.StupiBot import StupiBot
import gymnasium as gym
import numpy as np
from gymnasium import spaces
from Clases.Entrada import entrada_vacia
from Clases.MotorCombate import MotorCombate
from Clases.StupiBot import StupiBot
from Constants.ConstantsH import (
    ALTO_ARENA,
    ANCHO_ARENA,
    COOLDOWN_ATAQUE_FRAMES,
    COOLDOWN_DASH_FRAMES,
    COOLDOWN_GADGET_FRAMES,
    DURACION_PARTIDA_FRAMES,
    VIDA_MAX,)
#we create the class env to pass down the data to the AI which is going to play
class SmashKnightEnv(gym.Env):
    def __init__(self, rol=1, frame_skip=3, oponente_factory=None, inicio_aleatorio=False, max_frames=None):
        super().__init__()
        #we differentiate whether he is Knight = 1 or Hornet = 2
        self.rol = rol
        self.frame_skip = frame_skip
        self.oponente_factory = oponente_factory
        self.inicio_aleatorio = inicio_aleatorio
        self.max_frames = max_frames if max_frames is not None else DURACION_PARTIDA_FRAMES
        self.motor = MotorCombate()
        self.oponente = self._crear_oponente()
        #and give the action and observation space to gymnasium
        self.action_space = spaces.Discrete(11)
        self.observation_space = spaces.Box(low=-1.0, high=1.0,
                                            shape=(24,), dtype=np.float32)

    def _crear_oponente(self):
        if self.oponente_factory is not None:
            return self.oponente_factory()
        return StupiBot(2 if self.rol == 1 else 1)

    #here we are turning the data into numbers that go from 0 to 1 in order to facilitate the AIs work
    def _obtener_obs(self):
        if self.rol == 1:
            yo = self.motor.knight
            rival = self.motor.hornet
        else:
            yo = self.motor.hornet
            rival = self.motor.knight

        #we get the enemy proyectile had there been one
        proy_rivales = [p for p in self.motor.proyectiles if p.dueno is rival]
        if proy_rivales:
            p = min(proy_rivales, key=lambda proj: abs(proj.x - yo.x))
            obs_proy = [
                1.0,
                (p.x - yo.x) / ANCHO_ARENA,
                (p.y - yo.y) / ALTO_ARENA,
                float(p.direccion),
            ]
        else:
            obs_proy = [0.0, 0.0, 0.0, 0.0]

        #now all the other data we turn it through arrays
        obs = np.array(
            [
                # The character
                yo.x / ANCHO_ARENA,
                yo.y / ALTO_ARENA,
                yo.vx / 10.0,
                yo.vy / 10.0,
                float(yo.direccion),
                yo.vida / VIDA_MAX,
                float(yo.en_suelo),
                float(yo.es_invulnerable),
                yo.cooldown_ataque / COOLDOWN_ATAQUE_FRAMES,
                yo.cooldown_dash / COOLDOWN_DASH_FRAMES,
                yo.cooldown_gadget / COOLDOWN_GADGET_FRAMES,
                # Rival + distance
                (rival.x - yo.x) / ANCHO_ARENA,
                (rival.y - yo.y) / ALTO_ARENA,
                rival.vx / 10.0,
                rival.vy / 10.0,
                float(rival.direccion),
                rival.vida / VIDA_MAX,
                float(rival.ataque_frames > 0),
                rival.cooldown_gadget / COOLDOWN_GADGET_FRAMES,
                # Enemy proyectile
                *obs_proy,
                # remaining time
                self.motor.tiempo_restante / DURACION_PARTIDA_FRAMES,
            ],
            dtype=np.float32,
        )
        return np.clip(obs, -1.0, 1.0)

    def _accion_a_entrada(self, action, yo):
        if action == 0:
            return entrada_vacia()
        elif action == 1:
            return entrada_vacia(izq=True)
        elif action == 2:
            return entrada_vacia(der=True)
        elif action == 3:
            return entrada_vacia(saltar=True, saltar_nuevo=yo.en_suelo)
        elif action == 4:
            return entrada_vacia(izq=True, saltar=True, saltar_nuevo=yo.en_suelo)
        elif action == 5:
            return entrada_vacia(der=True, saltar=True, saltar_nuevo=yo.en_suelo)
        elif action == 6:
            return entrada_vacia(atacar=True)
        elif action == 7:
            return entrada_vacia(atacar=True, arriba=True)
        elif action == 8:
            return entrada_vacia(atacar=True, abajo=True)
        elif action == 9:
            return entrada_vacia(dash=True)
        elif action == 10:
            return entrada_vacia(gadget=True)
        return entrada_vacia()

    def reset(self, seed=None, options=None):
        #we reset gym, which is mandatory to keep randomness
        super().reset(seed=seed)
        #we reset everything
        self.motor.reset()
        self.motor.tiempo_restante = self.max_frames
        # Posiciones iniciales variadas en entrenamiento para evitar memorizar una apertura
        if self.inicio_aleatorio:
            self.motor.knight.x = float(self.np_random.integers(24, 140))
            self.motor.hornet.x = float(self.np_random.integers(164, 280))
            if self.np_random.random() < 0.35:
                self.motor.knight.x = float(self.np_random.integers(52, 96))
                self.motor.knight.y = 96.0
            if self.np_random.random() < 0.35:
                self.motor.hornet.x = float(self.np_random.integers(212, 256))
                self.motor.hornet.y = 96.0
        #we also reset the opponent
        self.oponente = self._crear_oponente()
        return self._obtener_obs(), {}

    def step(self, action):
        yo = self.motor.knight if self.rol == 1 else self.motor.hornet
        rival = self.motor.hornet if self.rol == 1 else self.motor.knight
        dist_antes = abs(rival.x - yo.x) + abs(rival.y - yo.y)

        dano_hecho = 0
        dano_recibido = 0
        resumen = {"terminado": False, "ganador": None}

        for _ in range(self.frame_skip):
            entrada_ia = self._accion_a_entrada(action, yo)
            entrada_rival = self.oponente.decidir(self.motor)

            if self.rol == 1:
                resumen = self.motor.step(entrada_ia, entrada_rival)
                dano_hecho += resumen["dano_a_hornet"]
                dano_recibido += resumen["dano_a_knight"]
            else:
                resumen = self.motor.step(entrada_rival, entrada_ia)
                dano_hecho += resumen["dano_a_knight"]
                dano_recibido += resumen["dano_a_hornet"]

            if resumen["terminado"]:
                break

        dist_despues = abs(rival.x - yo.x) + abs(rival.y - yo.y)
        # Incentivo suave por acercarse cuando están lejos (evita huidas pasivas)
        shaping_dist = 0.02 * (dist_antes - dist_despues) / 16.0 if dist_antes > 28 else 0.0

        # Premiar más atacar (+0.25) que evitar daño (-0.10) para fomentar combates activos
        reward = 0.25 * dano_hecho - 0.10 * dano_recibido + shaping_dist - 0.005

        terminated = (not self.motor.knight.esta_vivo) or (not self.motor.hornet.esta_vivo)
        truncated = resumen["terminado"] and not terminated

        if terminated and resumen["ganador"] is not None:
            mi_nombre = "KNIGHT" if self.rol == 1 else "HORNET"
            if mi_nombre in resumen["ganador"]:
                # Solo se premia ganar por KO real (+ bonus por acabar rápido)
                bonus_velocidad = 10.0 * (self.motor.tiempo_restante / self.max_frames)
                reward += 15.0 + bonus_velocidad
            elif "EMPATE" in resumen["ganador"]:
                reward -= 5.0
            else:
                reward -= 15.0
        elif truncated:
            # Si se acaba el tiempo sin KO, AMBOS pierden (prohibido campear por tiempo)
            reward -= 10.0

        info = {"ganador": resumen["ganador"]}

        return self._obtener_obs(), float(reward), terminated, truncated, info