from flask import Flask, request, jsonify, render_template
import subprocess
import threading
import time
import checkers

# A dictionary to hold persistent game sessions
sessions = {}

# A class to manage the subprocess and its I/O
class GameProcessManager:
    def __init__(self):
        self.game = checkers.checkers()
        self.move_number = 1
        self.move_history = []
        self.max_player = 0
        self.depth = 1


    def get_best_move(self):
        best_move, score = self.game.get_best_move(depth=self.depth, maximizing_player=self.max_player)
        self.game.apply_move(best_move, self.max_player)
        return best_move, score
    
    def make_move(self, move):
        if self.game.forceMove(move[0], move[1]):
            self.move_number += 1
            prev_move = (self.game.whitePieces.board,
                            self.game.blackPieces.board,
                            self.game.whiteKings.board,
                            self.game.blackKings.board)
            
            move_data = (move, prev_move, self.max_player)
            self.move_history.append(move_data)
            return True
        
    def reverse_move(self):
        if self.move_history:
            last_move = self.move_history.pop()
            self.game.undo_move(last_move[0], last_move[1], last_move[2])
            self.move_number -= 1
            return True
        return False
    
    def get_valid_moves(self, square):
      moves = []
      for move in self.game.computeMoves(square, 1):
        moves.append({"from": move.start, "to": move.end, 
                      "captures": move.captured, 'is_jump': move.is_jump})
      return moves




# Initialize Flask
app = Flask(__name__)
# Replace 'checkers.py' with 'checkers.exe' if you have it compiled

@app.route('/')
def home():
    return render_template('frontend.html')

@app.route('/start-session', methods=['POST'])
def start_session():
    # Use a simple unique ID for this example
    session_id = request.json.get('session_id')
    if session_id not in sessions or request.json.get('new_session'):
        sessions[session_id] = GameProcessManager()
        return jsonify({'message': 'Session started.', 'id': session_id})
    return jsonify({'message': 'Session already exists.'})

@app.route('/new-game', methods=['POST'])
def start_game():
    # Use a simple unique ID for this example
    session_id = request.json.get('session_id')
    if sessions[session_id]:
        sessions[session_id] = GameProcessManager()
        return jsonify({'message': 'Game restarted successfully', 'id': session_id})
    return jsonify({'message': 'Session does not exist.'})

@app.route('/change-depth', methods=['POST'])
def changeDepth():
    # Use a simple unique ID for this example
    session_id = request.json.get('session_id')
    if sessions[session_id]:
        previous_depth = sessions[session_id].depth
        sessions[session_id].depth = request.json.get('depth')
        return jsonify({'message': 'Depth changed successfully', 'id': session_id, 'change': f'{previous_depth} -> {sessions[session_id].depth}'})
    return jsonify({'message': 'Session does not exist.'})

@app.route('/send-move', methods=['POST'])
def send_move():
    session_id = request.json.get('session_id')
    user_move = request.json.get('move')
    
    if session_id in sessions:
      acceptance = sessions[session_id].make_move((user_move["from"], user_move["to"]))
      if acceptance:
        output = sessions[session_id].get_best_move()
        print(output)
        return jsonify({'accepted': acceptance, 'userMove': user_move, 
                        'data': {'best_move': {"from": output[0].start, "to": output[0].end},
                                 'evaluation': output[1],
                                 'is_jump': output[0].is_jump, 'captures': output[0].captured
                                 }})
    return jsonify({'error': 'Invalid session ID.'}), 400

@app.route('/get-valid-move', methods=['POST'])
def getMove():
    session_id = request.json.get('session_id')
    square = request.json.get('square')
        
    if session_id in sessions:
      moves = sessions[session_id].get_valid_moves(square)
      return jsonify({'SquareClicked': square, 'possible_moves': moves })
    return jsonify({'error': 'Invalid session ID.', 'session_id': session_id}), 400

@app.route('/undo-move', methods=['POST'])
def undoMove():
    session_id = request.json.get('session_id')

    
    if session_id in sessions:
      if sessions[session_id].reverse_move():
      	output = jsonify({'status' : 'OK', 'message': 'Last move undone.'})
      else:
        output = jsonify({'status' : 'failed', 'message': 'Could not undo the last move'})
      return output
    return jsonify({'error': 'Invalid session ID.', 'session_id': session_id}), 400

if __name__ == '__main__':
    app.run(debug=True)