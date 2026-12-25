"""created by Pablo Martinez in Dec 2026
Universidad Carlos III de Madrid
"""
import csv
import os
import matplotlib.pyplot as plt

RUTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_RESULTS = os.path.join (RUTA_RAIZ, "results")

EXPERIMENTOS = {
    "PPO Knight": "ppo_knight.csv",
    "PPO Hornet": "ppo_hornet.csv",
    "DQN Knight": "dqn_knight.csv",
    "A2C Knight": "a2c_knight.csv",
}


def leer_csv(ruta):
    steps, win_rates, rewards, duraciones = [], [], [], []
    with open(ruta, "r") as f:
        for fila in csv.DictReader(f):
            steps.append(int(fila["timesteps"]))
            win_rates.append(float(fila["win_rate"]))
            rewards.append(float(fila["mean_reward"]))
            duraciones.append(float(fila["mean_steps"]))
    return steps, win_rates, rewards, duraciones


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    for etiqueta, nombre_csv in EXPERIMENTOS.items():
        ruta = os.path.join(CARPETA_RESULTS, nombre_csv)
        if not os.path.exists(ruta):
            continue
        steps, win_rates, rewards, _ = leer_csv(ruta)
        steps_k = [s / 1000 for s in steps]  # eje X en miles (k) para leerlo mejor
        ax1.plot(steps_k, win_rates, marker="o", linewidth=2, label=etiqueta)
        ax2.plot(steps_k, rewards, marker="o", linewidth=2, label=etiqueta)

    ax1.set_title("Win Rate vs StupiBot")
    ax1.set_xlabel("Timesteps (thousands)")
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_ylim(-5, 105)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.set_title("Mean Episode Reward")
    ax2.set_xlabel("Timesteps (thousands)")
    ax2.set_ylabel("Mean Reward")
    ax2.axhline(0, color="gray", linestyle="--", alpha=0.6)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    salida = os.path.join(CARPETA_RESULTS, "comparativa.png")
    plt.savefig(salida, dpi=150)
    print(f"Gráfica guardada en: {salida}")
    graficar_selfplay()
    plt.show()


def graficar_selfplay():
    """Genera results/selfplay.png con el balance Knight vs Hornet y la duración media por ronda."""
    ruta = os.path.join(CARPETA_RESULTS, "selfplay.csv")
    if not os.path.exists(ruta):
        return

    rondas, wr_k, wr_h, duraciones = [], [], [], []
    with open(ruta, "r") as f:
        for fila in csv.DictReader(f):
            rondas.append(int(fila["ronda"]))
            wr_k.append(float(fila["knight_wr"]))
            wr_h.append(float(fila["hornet_wr"]))
            duraciones.append(float(fila["avg_sec"]))

    if not rondas:
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    ax1.plot(rondas, wr_k, marker="o", linewidth=2.5, label="PPO Knight")
    ax1.plot(rondas, wr_h, marker="s", linewidth=2.5, label="PPO Hornet")
    ax1.axhline(50, color="gray", linestyle="--", alpha=0.6, label="50% Balance")
    ax1.set_title("Self-Play Co-Evolution: Knight vs Hornet")
    ax1.set_xlabel("Self-Play Round")
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_xticks(rondas)
    ax1.set_ylim(-5, 105)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.plot(rondas, duraciones, marker="o", linewidth=2.5, color="#2ca02c")
    ax2.set_title("Average Match Duration (KO)")
    ax2.set_xlabel("Self-Play Round")
    ax2.set_ylabel("Duration (seconds)")
    ax2.set_xticks(rondas)
    ax2.set_ylim(0, max(duraciones) * 1.2)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    salida = os.path.join(CARPETA_RESULTS, "selfplay.png")
    plt.savefig(salida, dpi=150)
    print(f"Gráfica guardada en: {salida}")


if __name__ == "__main__":
    main()