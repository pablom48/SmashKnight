"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import argparse
import csv
import os
import sys
import time

# Permite ejecutar el script directamente desde la raíz o desde RL/
RUTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RUTA_RAIZ not in sys.path:
    sys.path.insert(0, RUTA_RAIZ)

from stable_baselines3 import A2C, DQN, PPO
from stable_baselines3.common.callbacks import BaseCallback

from RL.env import SmashKnightEnv

ALGORITMOS = {
    "ppo": PPO,
    "dqn": DQN,
    "a2c": A2C,
}

NOMBRES_ROL = {
    1: "knight",
    2: "hornet",
}


def evaluar_modelo(model, rol: int, n_combates: int = 10):
    """Evalúa el modelo contra StupiBot y devuelve win_rate, recompensa media y pasos medios."""
    env_eval = SmashKnightEnv(rol=rol)
    mi_nombre = "KNIGHT" if rol == 1 else "HORNET"

    victorias = 0
    empates = 0
    recompensas = []
    pasos_lista = []

    for i in range(n_combates):
        obs, _ = env_eval.reset(seed=1000 + i)
        terminado = False
        recompensa_ep = 0.0
        pasos = 0

        while not terminado:
            # 1er combate determinista, el resto estocásticos para medir consistencia real
            action, _ = model.predict(obs, deterministic=(i == 0))
            obs, reward, term, trunc, info = env_eval.step(int(action))
            recompensa_ep += reward
            pasos += 1
            terminado = term or trunc

        ganador = info.get("ganador") or ""
        if mi_nombre in ganador:
            victorias += 1
        elif "EMPATE" in ganador:
            empates += 1

        recompensas.append(recompensa_ep)
        pasos_lista.append(pasos)

    return {
        "win_rate": 100.0 * victorias / n_combates,
        "draw_rate": 100.0 * empates / n_combates,
        "mean_reward": sum(recompensas) / len(recompensas),
        "mean_steps": sum(pasos_lista) / len(pasos_lista),
    }


class RegistroCallback(BaseCallback):
    """Evalúa periódicamente durante el entrenamiento, guarda CSV y checkpoints."""

    def __init__(self, rol: int, eval_freq: int, csv_path: str, model_prefix: str, n_eval: int = 10):
        super().__init__()
        self.rol = rol
        self.eval_freq = eval_freq
        self.csv_path = csv_path
        self.model_prefix = model_prefix
        self.n_eval = n_eval
        self.mejor_reward = float("-inf")
        self.checkpoint_inicial_guardado = False
        self.proximo_eval = eval_freq

        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        os.makedirs(os.path.dirname(model_prefix), exist_ok=True)

        with open(self.csv_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["timesteps", "win_rate", "draw_rate", "mean_reward", "mean_steps"])

    def _on_step(self) -> bool:
        if self.num_timesteps >= self.proximo_eval:
            self.proximo_eval += self.eval_freq
            metricas = evaluar_modelo(self.model, self.rol, n_combates=self.n_eval)

            with open(self.csv_path, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    self.num_timesteps,
                    round(metricas["win_rate"], 2),
                    round(metricas["draw_rate"], 2),
                    round(metricas["mean_reward"], 3),
                    round(metricas["mean_steps"], 1),
                ])

            print(
                f"  [{self.num_timesteps:>7,} steps] "
                f"win_rate={metricas['win_rate']:5.1f}% | "
                f"reward={metricas['mean_reward']:+6.2f} | "
                f"steps_ep={metricas['mean_steps']:5.1f}",
                flush=True,
            )

            # Guardar checkpoint temprano (útil para comparar principiante vs experto)
            if not self.checkpoint_inicial_guardado:
                self.model.save(f"{self.model_prefix}_early")
                self.checkpoint_inicial_guardado = True

            # Guardar el mejor modelo hasta el momento
            if metricas["mean_reward"] > self.mejor_reward:
                self.mejor_reward = metricas["mean_reward"]
                self.model.save(f"{self.model_prefix}_best")

        return True


def entrenar(algoritmo: str, rol: int, total_timesteps: int = 50_000, eval_freq: int = 10_000, seed: int = 42):
    """Entrena un agente RL para Knight (rol=1) o Hornet (rol=2) contra StupiBot."""
    algo_key = algoritmo.lower()
    if algo_key not in ALGORITMOS:
        raise ValueError(f"Algoritmo no soportado: {algoritmo}. Usa uno de {list(ALGORITMOS)}")

    nombre_rol = NOMBRES_ROL[rol]
    csv_path = os.path.join(RUTA_RAIZ, "results", f"{algo_key}_{nombre_rol}.csv")
    model_prefix = os.path.join(RUTA_RAIZ, "models", f"{algo_key}_{nombre_rol}")

    print(f"\n=== Entrenando {algo_key.upper()} como {nombre_rol.upper()} ({total_timesteps:,} steps) ===", flush=True)
    t0 = time.time()

    env = SmashKnightEnv(rol=rol)
    clase_algo = ALGORITMOS[algo_key]
    model = clase_algo("MlpPolicy", env, seed=seed, verbose=0)

    callback = RegistroCallback(
        rol=rol,
        eval_freq=eval_freq,
        csv_path=csv_path,
        model_prefix=model_prefix,
        n_eval=10,
    )
    model.learn(total_timesteps=total_timesteps, callback=callback)
    model.save(f"{model_prefix}_final")

    duracion = time.time() - t0
    print(f"=== Terminado en {duracion:.1f}s | CSV: {csv_path} ===", flush=True)
    return model


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Entrena agentes RL en SmashKnight.")
    parser.add_argument("--algo", default="ppo", choices=list(ALGORITMOS.keys()))
    parser.add_argument("--rol", type=int, default=1, choices=[1, 2], help="1=Knight, 2=Hornet")
    parser.add_argument("--steps", type=int, default=50_000)
    parser.add_argument("--eval-freq", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    entrenar(args.algo, args.rol, total_timesteps=args.steps, eval_freq=args.eval_freq, seed=args.seed)
