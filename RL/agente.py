"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import os
from stable_baselines3 import A2C, DQN, PPO

from RL.env import SmashKnightEnv

RUTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_MODELS = os.path.join(RUTA_RAIZ, "models")

ALGORITMOS = {
    "ppo": PPO,
    "dqn": DQN,
    "a2c": A2C,
}

NOMBRES_ROL = {
    1: "knight",
    2: "hornet",
}


class AgenteRL:
    """Envuelve un modelo entrenado de Stable-Baselines3 con la misma interfaz que StupiBot."""

    def __init__(
        self,
        rol: int,
        algoritmo: str,
        ruta_modelo: str = None,
        frame_skip: int = 3,
        deterministic: bool = True,
        model=None,
    ):
        if rol not in (1, 2):
            raise ValueError("El rol debe ser 1 (Knight) o 2 (Hornet)")
        self.rol = rol
        self.algoritmo = algoritmo.lower()
        self.frame_skip = frame_skip
        self.deterministic = deterministic

        if model is not None:
            self.model = model
        else:
            clase_algo = ALGORITMOS[self.algoritmo]
            self.model = clase_algo.load(ruta_modelo)

        # Reutilizamos el formateo de observaciones y acciones del entorno de entrenamiento
        self._env = SmashKnightEnv(rol=rol, frame_skip=frame_skip)
        self._contador = 0
        self._ultima_accion = 0

    def decidir(self, motor):
        """Devuelve el diccionario de entrada para el frame actual respetando frame_skip."""
        self._env.motor = motor
        if self._contador % self.frame_skip == 0:
            obs = self._env._obtener_obs()
            accion, _ = self.model.predict(obs, deterministic=self.deterministic)
            self._ultima_accion = int(accion)
        self._contador += 1

        yo = motor.knight if self.rol == 1 else motor.hornet
        return self._env._accion_a_entrada(self._ultima_accion, yo)


def modelos_disponibles(rol: int):
    """Devuelve lista de (etiqueta, algo, ruta_zip) para los modelos guardados de ese rol."""
    nombre_rol = NOMBRES_ROL[rol]
    candidatos = [
        ("PPO SELFPLAY", "ppo", f"ppo_{nombre_rol}_selfplay.zip"),
        ("PPO", "ppo", f"ppo_{nombre_rol}_best.zip"),
        ("PPO EARLY", "ppo", f"ppo_{nombre_rol}_early.zip"),
        ("DQN", "dqn", f"dqn_{nombre_rol}_best.zip"),
        ("A2C", "a2c", f"a2c_{nombre_rol}_best.zip"),
    ]
    encontrados = []
    for etiqueta, algo, archivo in candidatos:
        ruta = os.path.join(CARPETA_MODELS, archivo)
        if os.path.exists(ruta):
            encontrados.append((etiqueta, algo, ruta))
    return encontrados
