from flask import Blueprint
import controllers as c

api = Blueprint("api", __name__)

api.add_url_rule("/tasks", view_func=c.create_task, methods=["POST"])
api.add_url_rule("/tasks", view_func=c.list_tasks, methods=["GET"])
api.add_url_rule("/tasks/<int:task_id>", view_func=c.get_task, methods=["GET"])
api.add_url_rule("/tasks/<int:task_id>", view_func=c.update_task, methods=["PUT"])
api.add_url_rule("/tasks/<int:task_id>", view_func=c.delete_task, methods=["DELETE"])


@api.route("/tasks/<int:task_id>/complete", methods=["PATCH"])
def complete(task_id):
    return c.set_status(task_id, "completed")


@api.route("/tasks/<int:task_id>/pending", methods=["PATCH"])
def pending(task_id):
    return c.set_status(task_id, "pending")
