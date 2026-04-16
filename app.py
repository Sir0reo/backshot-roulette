from flask import Flask, render_template, jsonify, request
import os
from Buckshot import BuckshotGame

app = Flask(__name__)
game = BuckshotGame()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_game():
    game.start_game()
    return jsonify(game.get_state())

@app.route('/api/state', methods=['GET'])
def get_state():
    return jsonify(game.get_state())

@app.route('/api/action', methods=['POST'])
def action():
    data = request.json
    action_type = data.get('type')
    player = data.get('player') # 1 or 2
    
    if action_type == 'use_item':
        item_name = data.get('item')
        result = game.use_item(player, item_name)
    elif action_type == 'shoot':
        target = data.get('target')
        result = game.shoot(player, target)
    else:
        return jsonify({"success": False, "message": "Invalid action"}), 400
        
    return jsonify(result)

@app.route('/api/start_next_round', methods=['POST'])
def start_next_round():
    game.start_round()
    return jsonify(game.get_state())

if __name__ == '__main__':
    # Bind to 0.0.0.0 and use PORT from environment for Replit compatibility
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
