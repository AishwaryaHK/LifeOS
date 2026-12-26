
from pathlib import Path
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Database configuration
project_root = Path(__file__).resolve().parent.parent

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{project_root / 'lifeos.db'}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Task database model
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(20), default="Medium")
    status = db.Column(db.String(20), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Home page
@app.route("/")
def home():
    tasks = Task.query.order_by(Task.id.desc()).all()
    return render_template("index.html", tasks=tasks)


# Add a new task

@app.route("/add-task", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "Medium")

    if priority not in ["Low", "Medium", "High"]:
        priority = "Medium"

    if title:
        new_task = Task(
            title=title,
            priority=priority
        )

        db.session.add(new_task)
        db.session.commit()

    return redirect("/")


# Complete a task
@app.route("/complete-task/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    task = db.session.get(Task, task_id)

    if task:
        task.status = "Completed"
        db.session.commit()

    return redirect("/")


# Delete a task
@app.route("/delete-task/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    task = db.session.get(Task, task_id)

    if task:
        db.session.delete(task)
        db.session.commit()

    return redirect("/")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
