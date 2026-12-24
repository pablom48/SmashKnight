"""Tests unitarios de la lógica de combate sin ventana gráfica."""
from Clases.Entrada import entrada_vacia
from Clases.MotorCombate import MotorCombate
from Constants.ConstantsH import (
    ANCHO_LUCHADOR,
    CASILLA,
    COOLDOWN_GADGET_FRAMES,
    DANO_ALMA,
    DANO_ESPADA,
    DANO_SILKSPEAR,
    DASH_DISTANCIA_KNIGHT,
    DASH_FRAMES_KNIGHT,
    IMPULSO_POGO,
    VIDA_MAX,
)


def _asentar_en_suelo(motor, frames=3):
    for _ in range(frames):
        motor.step(entrada_vacia(), entrada_vacia())


def test_movimiento_gravedad_y_colisiones_arena():
    motor = MotorCombate()
    # Soltar al Caballero en el aire y comprobar que cae hasta el suelo (fila 9 = 144 px)
    motor.knight.y = 5 * CASILLA
    for _ in range(40):
        motor.step(entrada_vacia(), entrada_vacia())
    assert motor.knight.en_suelo
    assert motor.knight.y == 9 * CASILLA

    # Caminar hacia la izquierda debe chocar con la pared izquierda (x == CASILLA)
    for _ in range(30):
        motor.step(entrada_vacia(izq=True), entrada_vacia())
    assert motor.knight.x == CASILLA

    # Salto mantenido del Caballero supera las 3 casillas (48 px); Hornet salta más
    motor.reset()
    _asentar_en_suelo(motor)
    y_ini_k = motor.knight.y
    y_ini_h = motor.hornet.y
    min_k, min_h = y_ini_k, y_ini_h
    for frame in range(25):
        ek = entrada_vacia(saltar=True, saltar_nuevo=(frame == 0))
        eh = entrada_vacia(saltar=True, saltar_nuevo=(frame == 0))
        motor.step(ek, eh)
        min_k = min(min_k, motor.knight.y)
        min_h = min(min_h, motor.hornet.y)
    altura_k = y_ini_k - min_k
    altura_h = y_ini_h - min_h
    assert altura_k > 3 * CASILLA
    assert altura_h > altura_k


def test_golpe_melee_y_iframes():
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    motor.knight.x = 100.0
    motor.knight.direccion = 1
    motor.hornet.x = 120.0

    # Primer frame del espadazo: hace DANO_ESPADA una sola vez
    res1 = motor.step(entrada_vacia(atacar=True), entrada_vacia())
    assert res1["dano_a_hornet"] == DANO_ESPADA
    assert motor.hornet.vida == VIDA_MAX - DANO_ESPADA
    assert motor.hornet.frames_invuln > 0

    # Durante los siguientes frames del mismo espadazo y los i-frames no debe recibir más daño
    for _ in range(5):
        res = motor.step(entrada_vacia(), entrada_vacia())
        assert res["dano_a_hornet"] == 0
    assert motor.hornet.vida == VIDA_MAX - DANO_ESPADA


def test_pogo_en_el_aire():
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    # Colocar a Knight en el aire justo encima de Hornet
    motor.hornet.x = 140.0
    motor.hornet.y = 9 * CASILLA
    motor.knight.x = 140.0
    motor.knight.y = 9 * CASILLA - 20.0
    motor.knight.en_suelo = False
    motor.knight.vy = 2.0

    res = motor.step(entrada_vacia(abajo=True, atacar=True), entrada_vacia())
    assert res["dano_a_hornet"] == DANO_ESPADA
    assert motor.knight.vy == IMPULSO_POGO


def test_dash_asimetria_knight_atraviesa_y_es_inmune():
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    motor.knight.x = 80.0
    motor.knight.direccion = 1
    motor.hornet.x = 98.0
    motor.hornet.direccion = -1

    # Knight hace dash hacia Hornet mientras Hornet ataca
    res = motor.step(entrada_vacia(dash=True), entrada_vacia(atacar=True))
    assert motor.knight.es_invulnerable
    assert res["dano_a_knight"] == 0

    for _ in range(DASH_FRAMES_KNIGHT - 1):
        res = motor.step(entrada_vacia(), entrada_vacia())
        assert res["dano_a_knight"] == 0

    # Atravesó a Hornet recorriendo la distancia completa del dash
    assert motor.knight.x == 80.0 + DASH_DISTANCIA_KNIGHT
    assert motor.knight.vida == VIDA_MAX


def test_dash_asimetria_hornet_no_atraviesa():
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    motor.knight.x = 80.0
    motor.knight.direccion = 1
    motor.hornet.x = 98.0
    motor.hornet.direccion = -1

    # Hornet hace dash hacia Knight mientras Knight ataca: se frena y recibe daño
    res = motor.step(entrada_vacia(atacar=True), entrada_vacia(dash=True))
    assert not motor.hornet.es_invulnerable or motor.hornet.frames_invuln > 0
    assert motor.hornet.x == motor.knight.x + ANCHO_LUCHADOR
    assert res["dano_a_hornet"] == DANO_ESPADA


def test_disparo_alma_dano_y_cooldown():
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    motor.knight.x = 64.0
    motor.knight.direccion = 1
    motor.hornet.x = 140.0

    motor.step(entrada_vacia(gadget=True), entrada_vacia())
    assert len(motor.proyectiles) == 1
    assert motor.knight.cooldown_gadget == COOLDOWN_GADGET_FRAMES

    # Intentar lanzar de nuevo en cooldown no genera otro proyectil
    motor.step(entrada_vacia(gadget=True), entrada_vacia())
    assert len(motor.proyectiles) == 1

    # Avanzar hasta que el Disparo de Alma impacte a Hornet
    dano_total = 0
    for _ in range(30):
        res = motor.step(entrada_vacia(), entrada_vacia())
        dano_total += res["dano_a_hornet"]
    assert dano_total == DANO_ALMA
    assert len(motor.proyectiles) == 0


def test_silkspear_dano_boomerang_y_cooldown():
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    motor.knight.x = 120.0
    motor.hornet.x = 160.0
    motor.hornet.direccion = -1

    res0 = motor.step(entrada_vacia(), entrada_vacia(gadget=True))
    assert len(motor.proyectiles) == 1
    assert motor.hornet.cooldown_gadget == COOLDOWN_GADGET_FRAMES

    # Golpea a Knight una sola vez y vuelve hacia Hornet hasta desaparecer
    dano_total = res0["dano_a_knight"]
    for _ in range(25):
        res = motor.step(entrada_vacia(), entrada_vacia())
        dano_total += res["dano_a_knight"]
    assert dano_total == DANO_SILKSPEAR
    assert len(motor.proyectiles) == 0

    # Sin rival delante, viaja 4 casillas y regresa automáticamente
    motor.reset()
    _asentar_en_suelo(motor)
    motor.knight.x = 2 * CASILLA
    motor.hornet.x = 15 * CASILLA
    motor.hornet.direccion = -1
    motor.step(entrada_vacia(), entrada_vacia(gadget=True))
    assert len(motor.proyectiles) == 1
    for _ in range(20):
        motor.step(entrada_vacia(), entrada_vacia())
    assert len(motor.proyectiles) == 0


def test_fin_combate_por_ko_y_por_tiempo():
    # Fin por KO
    motor = MotorCombate()
    _asentar_en_suelo(motor)
    motor.knight.x = 100.0
    motor.knight.direccion = 1
    motor.hornet.x = 120.0
    motor.hornet.vida = DANO_ESPADA

    res = motor.step(entrada_vacia(atacar=True), entrada_vacia())
    assert res["terminado"] is True
    assert res["ganador"] == "GANA KNIGHT"

    # Llamadas extra tras terminar no modifican el resultado
    res_extra = motor.step(entrada_vacia(), entrada_vacia())
    assert res_extra["terminado"] is True
    assert res_extra["dano_a_knight"] == 0
    assert res_extra["dano_a_hornet"] == 0

    # Fin por tiempo: gana quien tenga más vida
    motor.reset()
    motor.knight.vida = 80
    motor.hornet.vida = 50
    motor.tiempo_restante = 1
    res_t = motor.step(entrada_vacia(), entrada_vacia())
    assert res_t["terminado"] is True
    assert res_t["ganador"] == "TIEMPO: GANA KNIGHT"

    # Empate por tiempo
    motor.reset()
    motor.tiempo_restante = 1
    res_e = motor.step(entrada_vacia(), entrada_vacia())
    assert res_e["terminado"] is True
    assert res_e["ganador"] == "TIEMPO: EMPATE"
