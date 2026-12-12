from datetime import date
from flask import request, jsonify
from sqlalchemy import or_
from extensions import db
from models import Task

STATUSES = ["pending", "completed"]
PRIORITIES = ["low", "medium", "high"]


def error(message, status):
    return jsonify({"error": message}), status


def validate(data, partial=False):
    """Check the incoming data and return a list of problems."""
    errors = []
    if not partial or "title" in data:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            errors.append("title is required and must be text")
    if "status" in data and data["status"] not in STATUSES:
        errors.append("status must be 'pending' or 'completed'")
    if "priority" in data and data["priority"] not in PRIORITIES:
        errors.append("priority must be 'low', 'medium' or 'high'")
    if data.get("due_date") is not None:
        try:
            date.fromisoformat(data["due_date"])
        except (ValueError, TypeError):
            errors.append("due_date must be in YYYY-MM-DD format")
    return errors


def to_date(value):
    return date.fromisoformat(value) if value else None


# ---------- Add ----------
def create_task():
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate(data)
    if errors:
        return jsonify({"errors": errors}), 400
    task = Task(
        title=data["title"].strip(),
        description=data.get("description"),
        status=data.get("status", "pending"),
        priority=data.get("priority", "medium"),
        category=data.get("category"),
        due_date=to_date(data.get("due_date")),
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


# ---------- List: filter, search, sort, pages ----------
def list_tasks():
    query = Task.query

    status = request.args.get("status")        # ?status=pending
    if status:
        query = query.filter_by(status=status)
    priority = request.args.get("priority")    # ?priority=high
    if priority:
        query = query.filter_by(priority=priority)
    category = request.args.get("category")    # ?category=study
    if category:
        query = query.filter_by(category=category)
    search = request.args.get("search")        # ?search=homework
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Task.title.ilike(like),
                                 Task.description.ilike(like)))

    sort_by = request.args.get("sort_by", "id")
    if sort_by not in ["id", "title", "due_date", "priority", "created_at"]:
        sort_by = "id"
    column = getattr(Task, sort_by)
    order = request.args.get("order", "asc")
    query = query.order_by(column.desc() if order == "desc" else column.asc())

    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 100)
    result = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "tasks": [t.to_dict() for t in result.items],
        "page": result.page, "per_page": per_page,
        "total": result.total, "pages": result.pages,
    })


# ---------- Get one ----------
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return error("Task not found", 404)
    return jsonify(task.to_dict())


# ---------- Update ----------
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return error("Task not found", 404)
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate(data, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400
    task.title = data.get("title", task.title)
    task.description = data.get("description", task.description)
    task.status = data.get("status", task.status)
    task.priority = data.get("priority", task.priority)
    task.category = data.get("category", task.category)
    if "due_date" in data:
        task.due_date = to_date(data["due_date"])
    db.session.commit()
    return jsonify(task.to_dict())


# ---------- Mark completed or pending ----------
def set_status(task_id, new_status):
    task = db.session.get(Task, task_id)
    if not task:
        return error("Task not found", 404)
    task.status = new_status
    db.session.commit()
    return jsonify(task.to_dict())


# ---------- Delete ----------
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return error("Task not found", 404)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"})
