# Exercice 5

## Fonctionnalités modifier et supprimer

Code à ajouter au fichier app.py

```python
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
```

## Reconstruire les images automatiquement

Code à ajouter dans le fichier compose.yaml dans le sous-arbre du service backend !

```yaml
develop:
    watch:
    - action: sync
        path: ./backend
        target: /app
        ignore:
        - __pycache__/
        - .venv/
```

## Reconstruire l'image du backend lorsque les dépendances changent

Code à ajouter dans le fichier compose.yaml dans le sous-arbre du service backend->develop->watch

```yaml
- action: rebuild
          path: ./backend/requirements.txt
```