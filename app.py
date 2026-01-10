from flask import Flask, render_template, request, jsonify
import random
import time
import json

app = Flask(__name__)

# Game data storage (in a real app, you'd use a database)
games_data = {
    'whackamole': {
        'scores': []
    },
    'memory': {
        'scores': []
    },
    'reaction': {
        'scores': []
    }
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/games')
def games():
    return render_template('games.html')

@app.route('/game/<game_name>')
def game(game_name):
    if game_name in ['whackamole', 'memory', 'reaction']:
        return render_template(f'{game_name}.html')
    else:
        return "Game not found", 404

@app.route('/api/submit_score', methods=['POST'])
def submit_score():
    data = request.get_json()
    game_name = data.get('game')
    score = data.get('score')
    player_name = data.get('player_name', 'Anonymous')
    
    if game_name in games_data and score is not None:
        games_data[game_name]['scores'].append({
            'player': player_name,
            'score': score,
            'timestamp': time.time()
        })
        # Keep only top 10 scores
        games_data[game_name]['scores'] = sorted(
            games_data[game_name]['scores'], 
            key=lambda x: x['score'], 
            reverse=True
        )[:10]
        return jsonify({'status': 'success'})
    
    return jsonify({'status': 'error'}), 400

@app.route('/api/leaderboard/<game_name>')
def leaderboard(game_name):
    if game_name in games_data:
        return jsonify(games_data[game_name]['scores'][:10])
    return jsonify([])

@app.route('/api/start_game', methods=['POST'])
def start_game():
    data = request.get_json()
    game_name = data.get('game')
    difficulty = data.get('difficulty', 'easy')
    
    # Return game settings based on difficulty
    settings = {
        'whackamole': {
            'easy': {'time': 45, 'speed': {'min': 1000, 'max': 2000}},
            'medium': {'time': 30, 'speed': {'min': 700, 'max': 1500}},
            'hard': {'time': 20, 'speed': {'min': 400, 'max': 1000}}
        },
        'memory': {
            'easy': {'pairs': 6},
            'medium': {'pairs': 8},
            'hard': {'pairs': 12}
        },
        'reaction': {
            'easy': {'min_wait': 1000, 'max_wait': 3000},
            'medium': {'min_wait': 500, 'max_wait': 2500},
            'hard': {'min_wait': 200, 'max_wait': 1500}
        }
    }
    
    if game_name in settings and difficulty in settings[game_name]:
        return jsonify(settings[game_name][difficulty])
    
    return jsonify(settings[game_name]['easy'])

if __name__ == '__main__':
    app.run(debug=True, port=8080)