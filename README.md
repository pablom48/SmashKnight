## Protect Description 
SmashKnight is a combat mini game asymmetric inspired in Hollow Knight characters. Made in python and with the graphics 
detached from the game engine itself, and in a Gymnasium environment to compare RL algorithms (PPO, DQN, A2C) and train them first 
with a simple homemade bot (Stupibot) and then through Self-play
<img width="640" height="392" alt="pyxel-20261225-202421" src="https://github.com/user-attachments/assets/05b05545-6c03-45f7-b3d9-945f0c35eb86" />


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
<img width="1950" height="750" alt="image" src="https://github.com/user-attachments/assets/0e789c9a-faa3-4176-9ee1-e46015315f9c" />
PPO knight took a longer time to take off but was ultimately the one who got the better results, 100% win-rate and even fast KOs
DQN Knight took off really fast with a 60% win rate at 50000 steps, but less stable, and didn't reached 100%
A2C Knight got stuck after finding that he got better results hiding Than dying, so it learned to flight
PPO hornet was similar to PPO knight but got a lesser result, so it pointed out a clear misbalance in the combat which I fixed by buffing her and nerfing the knight 

## Experiment 2: Opponent Overitting, Reward Hacking and Self-Play
<img width="1950" height="750" alt="image" src="https://github.com/user-attachments/assets/11836c9d-f8b8-420c-ade5-68d445a11601" />
When training the PPOs with the Heuristic Bot I realized that they were overfited for such a simple bot, so in this second experiment I put the PPO to fight itself. 
In the first attempt Knight figured that it could shoot the SoulShot (which originally had infinite range) and win 100% of the time because of timeout. I had to limit its range to 6 squares (96 pixels) which was still longer than Hornet's shot, but not broken. I also raised hornet's damage from 10 to 15, and started to punish timeouts (as well as reducing training times to 45 seconds)
This allowed for a real coevolution where they got faster and way better (as shown in the grafic). Now they are very capable of fighting humans and most of the time they win against me. 

## Quick Start

```bash
pip install -r requirements.txt

# Play (Human vs Human, Human vs AI, or AI vs AI)
python main.py

# Run unit tests
pytest

# Train against heuristic baseline
python RL/train.py --algo ppo --rol 1 --steps 300000 --eval-freq 25000

# Train alternating Self-Play (Knight vs Hornet)
python RL/self_play.py --rondas 6 --steps-ronda 100000

# Regenerate plots
python RL/plot_result.py
```
