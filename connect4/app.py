from flask import Flask, render_template, request, jsonify
from game_logic import Connect4, PLAYER_PIECE, AI_PIECE

app = Flask(__name__)

# Estado global simple
game = Connect4()
AI_DEPTH = 4  # dificultad normal

@app.route('/')
def index():
    return render_template('index.html', board=game.board)

@app.route('/play', methods=['POST'])
def play():
    global game
    data = request.get_json()
    col = data.get('col')
    response = {'board': game.board, 'winner': None, 'message': None}
    if col is None:
        response['message'] = 'Col no recibida'
        return jsonify(response)
    try:
        col = int(col)
    except:
        response['message'] = 'Col inválida'
        return jsonify(response)
    # Jugador mueve
    if not game.is_valid_location(col):
        response['message'] = 'Columna llena'
        return jsonify(response)
    game.make_move(col, PLAYER_PIECE)
    if game.winning_move(PLAYER_PIECE):
        response['board'] = game.board
        response['winner'] = 'player'
        response['message'] = '¡HAS GANADO!'
        return jsonify(response)
    # IA mueve
    col_ai, score = game.minimax(game.board, AI_DEPTH, -float('inf'), float('inf'), True)
    if col_ai is None:
        # empate o no hay movimientos
        response['board'] = game.board
        response['winner'] = None
        response['message'] = 'Empate'
        return jsonify(response)
    game.make_move(col_ai, AI_PIECE)
    if game.winning_move(AI_PIECE):
        response['board'] = game.board
        response['winner'] = 'ai'
        response['message'] = '¡HAS PERDIDO!'
        return jsonify(response)
    response['board'] = game.board
    return jsonify(response)

@app.route('/reset', methods=['POST'])
def reset():
    global game
    game = Connect4()
    return jsonify({'board': game.board, 'message': 'Reiniciado'})

if __name__ == '__main__':
    app.run(debug=True)