import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from sqlalchemy.exc import OperationalError
import time
import pytest

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)

    def to_json(self):
        return {
            "id": self.id,
            "content": self.content,
            "completed": self.completed
        }

@app.route('/tasks', methods=['GET'])
def get_tasks():
    print("[INFO] Appel GET /tasks")
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([task.to_json() for task in tasks])

@app.route('/tasks', methods=['POST'])
def create_task():
    print("[INFO] Appel POST /tasks") 
    data = request.get_json()
    if not data or 'content' not in data:
        return jsonify({'error': 'Content is required'}), 400

    new_task = Task(content=data['content'])
    db.session.add(new_task)
    db.session.commit()
    return jsonify(new_task.to_json()), 201

def init_db():
    with app.app_context():
        for _ in range(10):
            try:
                db.create_all()
                print("Base de données connectée et initialisée !")
                break
            except OperationalError:
                print("La BDD n'est pas encore prête, nouvel essai dans 2s...")
                time.sleep(2)
                
@app.route('/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    task = Task.query.get(id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    data = request.get_json()

    if 'content' in data:
        task.content = data['content']
    if 'completed' in data:
        task.completed = data['completed']

    db.session.commit()
    return jsonify(task.to_json())

@app.route('/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    task = Task.query.get(id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted'})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=8080, debug=True)
