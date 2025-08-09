
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Challenge

# Variables de entorno
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'admin')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'juanca')

DATABASE_URI = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

VALID_DIFFICULTIES = {'bajo', 'medio', 'alto'}
VALID_STATES = {'pendiente', 'en proceso', 'completado'}

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
CORS(app)

db.init_app(app)
with app.app_context():
    db.create_all()

@app.route('/api/challenges', methods=['POST'])
def create_challenge():
    data = request.get_json() or {}
    required = ['title', 'short_description', 'category', 'difficulty']
    for f in required:
        if not data.get(f):
            return jsonify({'error': f'Campo requerido: {f}'}), 400

    difficulty = data['difficulty']
    if difficulty not in VALID_DIFFICULTIES:
        return jsonify({'error': 'difficulty must be one of: bajo, medio, alto'}), 400

    state = data.get('state', 'pendiente')
    if state not in VALID_STATES:
        return jsonify({'error': 'state must be pendiente, en proceso or completado'}), 400

    ch = Challenge(
        title=data['title'].strip(),
        short_description=data['short_description'].strip(),
        category=data['category'].strip(),
        difficulty=difficulty,
        state=state
    )
    db.session.add(ch)
    db.session.commit()
    return jsonify(ch.to_dict()), 201

@app.route('/api/challenges', methods=['GET'])
def list_challenges():
    category = request.args.get('category')
    difficulty = request.args.get('difficulty')

    q = Challenge.query
    if category:
        q = q.filter(Challenge.category == category)
    if difficulty:
        q = q.filter(Challenge.difficulty == difficulty)

    challenges = q.order_by(Challenge.created_at.desc()).all()
    return jsonify([c.to_dict() for c in challenges])

@app.route('/api/challenges/<int:cid>/state', methods=['PUT'])
def update_state(cid):
    data = request.get_json() or {}
    new_state = data.get('state')
    if not new_state:
        return jsonify({'error': 'Campo requerido: state'}), 400
    if new_state not in VALID_STATES:
        return jsonify({'error': 'state must be pendiente, en proceso or completado'}), 400

    ch = Challenge.query.get_or_404(cid)
    ch.state = new_state
    db.session.commit()
    return jsonify(ch.to_dict())

@app.route('/api/challenges/<int:cid>', methods=['DELETE'])
def delete_challenge(cid):
    ch = Challenge.query.get_or_404(cid)
    db.session.delete(ch)
    db.session.commit()
    return jsonify({'message': 'deleted'}), 200

if __name__ == '__main__':
    app.run(debug=True)
