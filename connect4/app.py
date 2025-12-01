from flask import Flask, render_template, request, jsonify
from game_logic import Conecta4, FICHA_JUGADOR, FICHA_IA

app = Flask(__name__)

# Estado global simple
game = Conecta4()
PROFUNDIDAD_IA = 4  # dificultad normal

@app.route('/')
def index():
    return render_template('index.html', tablero=game.tablero)

# Ruta para manejar el movimiento del jugador
@app.route('/play', methods=['POST'])
def play():
    # Manejar el movimiento del jugador y la respuesta de la IA
    global game
    data = request.get_json()
    columna = data.get('columna')
    # Respuesta inicial
    response = {'tablero': game.tablero, 'ganador': None, 'mensaje': None}
    # Validar entrada
    if columna is None:
        response['mensaje'] = 'Columna no recibida'
        return jsonify(response)
    # Convertir a entero
    try:
        columna = int(columna)
    # Manejar error de conversión
    except:
        response['mensaje'] = 'Columna inválida'
        return jsonify(response)
    # Jugador mueve
    if not game.ubicacion_valida(columna):
        # Columna llena
        response['mensaje'] = 'Columna llena'
        # Retornar estado sin cambios
        return jsonify(response)
    # Realizar movimiento del jugador
    game.hacer_movimiento(columna, FICHA_JUGADOR)
    # Verificar si el jugador ha ganado
    if game.movimiento_ganador(FICHA_JUGADOR):
        response['tablero'] = game.tablero
        response['ganador'] = 'jugador'
        response['mensaje'] = '¡HAS GANADO!'
        return jsonify(response)
    # IA mueve
    # Usar minimax con poda alfa-beta para decidir el movimiento
    col_ia, puntuacion = game.minimax_alfa_beta(game.tablero, PROFUNDIDAD_IA, -float('inf'), float('inf'), True)
    if col_ia is None:
        # empate o no hay movimientos
        response['tablero'] = game.tablero
        response['ganador'] = None
        response['mensaje'] = 'Empate'
        return jsonify(response)
    # Realizar movimiento de la IA
    game.hacer_movimiento(col_ia, FICHA_IA)
    # Verificar si la IA ha ganado
    if game.movimiento_ganador(FICHA_IA):
        response['tablero'] = game.tablero
        response['ganador'] = 'ia'
        response['mensaje'] = '¡HAS PERDIDO!'
        return jsonify(response)
    response['tablero'] = game.tablero
    return jsonify(response)

# Ruta para reiniciar el juego
@app.route('/reset', methods=['POST'])
def reset():
    global game
    game = Conecta4()
    return jsonify({'tablero': game.tablero, 'mensaje': 'Reiniciado'})

# Ejecutar la aplicación
if __name__ == '__main__':
    app.run(debug=True)