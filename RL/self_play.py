"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import argparse
import csv
import os
import random
import sys
import time

RUTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RUTA_RAIZ not in sys.path:
    sys.path.insert(0, RUTA_RAIZ)

from stable_baselines3 import PPO

from Clases.MotorCombate import MotorCombate
from Clases.StupiBot import StupiBot
from RL.agente import AgenteRL
from RL.env import SmashKnightEnv

CARPETA_MODELS = os.path.join(RUTA_RAIZ, "models")
CARPETA_RESULTS = os.path.join(RUTA_RAIZ, "results")


def crear_factory_pool(rol_oponente: int, pool_modelos: list, prob_stupibot: float = 0.25):
    """Devuelve una fábrica de oponentes que mezcla StupiBot + versiones pasadas/actuales del rival."""
    def factory():
        if not pool_modelos or random.random() < prob_stupibot:
            return StupiBot(rol_oponente)
        modelo_rival = random.choice(pool_modelos)
        # deterministic=False durante entrenamiento para que el rival sea más variado
        return AgenteRL(rol=rol_oponente, algoritmo="ppo", model=modelo_rival, deterministic=False)
    return factory


def evaluar_duelo(modelo_k, modelo_h, n_combates: int = 10):
    """Enfrenta a PPO Knight contra PPO Hornet y mide victorias de cada uno y duración media."""
    wins_k = 0
    wins_h = 0
    empates = 0
    duraciones = []

    for i in range(n_combates):
        motor = MotorCombate()
        # Pequeña variación de posición inicial para evaluar consistencia real
        rng = random.Random(500 + i)
        motor.knight.x = float(rng.randint(24, 110))
        motor.hornet.x = float(rng.randint(190, 280))

        ag_k = AgenteRL(1, "ppo", model=modelo_k, deterministic=(i == 0))
        ag_h = AgenteRL(2, "ppo", model=modelo_h, deterministic=(i == 0))

        frames = 0
        for _ in range(5400):
            r = motor.step(ag_k.decidir(motor), ag_h.decidir(motor))
            frames += 1
            if r["terminado"]:
                break

        ganador = motor.ganador or ""
        if "KNIGHT" in ganador:
            wins_k += 1
        elif "HORNET" in ganador:
            wins_h += 1
        else:
            empates += 1
        duraciones.append(frames / 30.0)  # segundos

    return {
        "knight_wr": 100.0 * wins_k / n_combates,
        "hornet_wr": 100.0 * wins_h / n_combates,
        "draw_wr": 100.0 * empates / n_combates,
        "avg_sec": sum(duraciones) / len(duraciones),
    }


def cargar_o_crear_ppo(ruta_base: str, env, seed: int):
    if os.path.exists(ruta_base):
        model = PPO.load(ruta_base, env=env)
        return model
    return PPO("MlpPolicy", env, seed=seed, verbose=0)


def clonar_en_memoria(model, rol: int, ruta_tmp: str):
    """Guarda y recarga una instantánea congelada del modelo para el pool de oponentes."""
    model.save(ruta_tmp)
    return PPO.load(ruta_tmp)


def entrenar_self_play(rondas: int = 6, steps_ronda: int = 100_000, seed: int = 42, max_frames: int = 45 * 30):
    os.makedirs(CARPETA_MODELS, exist_ok=True)
    os.makedirs(CARPETA_RESULTS, exist_ok=True)

    ruta_k_sp = os.path.join(CARPETA_MODELS, "ppo_knight_selfplay")
    ruta_h_sp = os.path.join(CARPETA_MODELS, "ppo_hornet_selfplay")
    csv_path = os.path.join(CARPETA_RESULTS, "selfplay.csv")

    # Empezamos desde cero con las recompensas nuevas (sin arrastrar el hábito pasivo anterior)
    env_k_init = SmashKnightEnv(rol=1, inicio_aleatorio=True, max_frames=max_frames)
    env_h_init = SmashKnightEnv(rol=2, inicio_aleatorio=True, max_frames=max_frames)

    model_k = PPO("MlpPolicy", env_k_init, seed=seed, verbose=0)
    model_h = PPO("MlpPolicy", env_h_init, seed=seed + 1, verbose=0)

    pool_k = []
    pool_h = []

    with open(csv_path, "w", newline="") as f:
        csv.writer(f).writerow(["ronda", "knight_wr", "hornet_wr", "draw_wr", "avg_sec"])

    print(f"\n=== SELF-PLAY: {rondas} rondas x {steps_ronda:,} steps (combates de {max_frames // 30}s) ===", flush=True)
    t0 = time.time()

    for ronda in range(1, rondas + 1):
        # 1. Entrenar Knight contra pool de Hornet (+25% StupiBot)
        env_k = SmashKnightEnv(
            rol=1,
            oponente_factory=crear_factory_pool(2, pool_h, prob_stupibot=0.25),
            inicio_aleatorio=True,
            max_frames=max_frames,
        )
        model_k.set_env(env_k)
        model_k.learn(total_timesteps=steps_ronda, reset_num_timesteps=False)
        pool_k.append(clonar_en_memoria(model_k, 1, ruta_k_sp))
        pool_k = pool_k[-4:]  # mantener las 4 versiones más recientes

        # 2. Entrenar Hornet contra pool de Knight (+25% StupiBot)
        env_h = SmashKnightEnv(
            rol=2,
            oponente_factory=crear_factory_pool(1, pool_k, prob_stupibot=0.25),
            inicio_aleatorio=True,
            max_frames=max_frames,
        )
        model_h.set_env(env_h)
        model_h.learn(total_timesteps=steps_ronda, reset_num_timesteps=False)
        pool_h.append(clonar_en_memoria(model_h, 2, ruta_h_sp))
        pool_h = pool_h[-4:]

        # 3. Evaluar duelo directo Knight vs Hornet
        duelo = evaluar_duelo(model_k, model_h, n_combates=10)
        with open(csv_path, "a", newline="") as f:
            csv.writer(f).writerow([
                ronda,
                round(duelo["knight_wr"], 1),
                round(duelo["hornet_wr"], 1),
                round(duelo["draw_wr"], 1),
                round(duelo["avg_sec"], 1),
            ])

        print(
            f"  [Ronda {ronda}/{rondas}] "
            f"Knight={duelo['knight_wr']:5.1f}% | "
            f"Hornet={duelo['hornet_wr']:5.1f}% | "
            f"Empates={duelo['draw_wr']:4.1f}% | "
            f"Duracion media={duelo['avg_sec']:5.1f}s",
            flush=True,
        )

    model_k.save(ruta_k_sp)
    model_h.save(ruta_h_sp)
    print(f"=== Self-Play terminado en {time.time() - t0:.1f}s | Modelos guardados como PPO SELFPLAY ===", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Entrenamiento Self-Play PPO Knight vs PPO Hornet.")
    parser.add_argument("--rondas", type=int, default=6)
    parser.add_argument("--steps-ronda", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    entrenar_self_play(rondas=args.rondas, steps_ronda=args.steps_ronda, seed=args.seed)
