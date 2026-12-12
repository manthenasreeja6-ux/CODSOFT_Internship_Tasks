from flask import Blueprint
import controllers as c

api = Blueprint("api", __name__)

api.add_url_rule("/contacts", view_func=c.create_contact, methods=["POST"])
api.add_url_rule("/contacts", view_func=c.list_contacts, methods=["GET"])
api.add_url_rule("/contacts/<int:contact_id>", view_func=c.get_contact, methods=["GET"])
api.add_url_rule("/contacts/<int:contact_id>", view_func=c.update_contact, methods=["PUT"])
api.add_url_rule("/contacts/<int:contact_id>", view_func=c.delete_contact, methods=["DELETE"])
