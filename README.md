## Protect Description 
SmashKnight is a combat mini game asymmetric inspired in Hollow Knight characters. Made in python and with the graphics 
detached from the game engine itself, and in a Gymnasium environment to compare RL algorithms (PPO, DQN, A2C) and train them first 
with a simple homemade bot (Stupibot) and then through Self-play

## Asymmetric Fighters
Max HP :       300     300
Melee Damage:  10      15
Move Speed:    3.0     3.6 
Jump:          7.5     8.0 
Dash:          40 px (invulnerable, phases through rival)  32 px (solid, blocked by rival)
Special Gadget: Soul Shot (20 dmg, 6-tile range, slow/wide) Silkspear (20 dmg, 4-tile boomerang, fast/thin)

## Architecture

Clases/MotorCombate.py: Pure-Python headless combat engine (reset(), step()), decoupled from rendering for fast RL training (~3,000 steps/sec on CPU).
Clases/Luchador.py, Knight.py, Hornet.py, Proyectil.py, Arena.py: Physics (variable jump, pogo, knockback, i-frames), hitboxes, and asymmetric abilities.
Clases/StupiBot.py: Rule-based baseline opponent made for reference (platform climbing, projectile dodging, spacing).
Clases/Juego.py: Pyxel visual interface with menu selector (Human, StupiBot, PPO, DQN, A2C, PPO Self-Play).
RL/env.py: Custom `Gymnasium` environment (Discrete(11) actions, 24-dim normalized observation vector, frame_skip=3).
RL/train.py, RL/self_play.py, RL/agente.py, RL/plot_result.py: Training, alternating league self-play, inference wrapper, and Matplotlib plotting.
tests/test_combate.py: Automated pytest unit tests for combat mechanics.

## Experiment 1: PPO vs. DQN vs. A2C against a Heuristic Baseline
