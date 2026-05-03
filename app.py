import os
from datetime import datetime
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy()

def create_app(test_config=None):
    app = Flask(__name__)

    database_url = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def home():
        return jsonify({
            "service": "task-api",
            "status": "running",
            "endpoints": ["/health", "/tasks", "/tasks/<id>"]
        }), 200

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.get("/tasks")
    def list_tasks():
        status = request.args.get("status")
        query = Task.query

        if status:
            if status not in {"todo", "in_progress", "done"}:
                return jsonify({"error": "status must be one of: todo, in_progress, done"}), 400
            query = query.filter_by(status=status)

        tasks = query.order_by(Task.created_at.desc()).all()
        return jsonify([task.to_dict() for task in tasks]), 200

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be valid JSON"}), 400

        title = data.get("title")
        description = data.get("description", "")
        priority = data.get("priority", "medium")
        status = data.get("status", "todo")

        validation_error = validate_task(title, priority, status)
        if validation_error:
            return jsonify({"error": validation_error}), 400

        task = Task(
            title=title.strip(),
            description=description.strip() if isinstance(description, str) else "",
            priority=priority,
            status=status
        )

        try:
            db.session.add(task)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify({"error": "Database error while creating task"}), 500

        return jsonify(task.to_dict()), 201

    @app.get("/tasks/<int:task_id>")
    def get_task(task_id):
        task = Task.query.get(task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(task.to_dict()), 200

    @app.patch("/tasks/<int:task_id>")
    def update_task(task_id):
        task = Task.query.get(task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be valid JSON"}), 400

        if "title" in data:
            title_error = validate_title(data["title"])
            if title_error:
                return jsonify({"error": title_error}), 400
            task.title = data["title"].strip()

        if "description" in data:
            if not isinstance(data["description"], str):
                return jsonify({"error": "description must be a string"}), 400
            task.description = data["description"].strip()

        if "priority" in data:
            if data["priority"] not in {"low", "medium", "high"}:
                return jsonify({"error": "priority must be one of: low, medium, high"}), 400
            task.priority = data["priority"]

        if "status" in data:
            if data["status"] not in {"todo", "in_progress", "done"}:
                return jsonify({"error": "status must be one of: todo, in_progress, done"}), 400
            task.status = data["status"]

        task.updated_at = datetime.utcnow()

        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify({"error": "Database error while updating task"}), 500

        return jsonify(task.to_dict()), 200

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id):
        task = Task.query.get(task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404

        try:
            db.session.delete(task)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify({"error": "Database error while deleting task"}), 500

        return jsonify({"message": "Task deleted"}), 200

    return app


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    priority = db.Column(db.String(10), nullable=False, default="medium")
    status = db.Column(db.String(20), nullable=False, default="todo")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at.isoformat() + "Z",
            "updated_at": self.updated_at.isoformat() + "Z" if self.updated_at else None
        }


def validate_title(title):
    if not isinstance(title, str) or not title.strip():
        return "title is required and must be a non-empty string"
    if len(title.strip()) > 120:
        return "title must be 120 characters or fewer"
    return None


def validate_task(title, priority, status):
    title_error = validate_title(title)
    if title_error:
        return title_error
    if priority not in {"low", "medium", "high"}:
        return "priority must be one of: low, medium, high"
    if status not in {"todo", "in_progress", "done"}:
        return "status must be one of: todo, in_progress, done"
    return None


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
