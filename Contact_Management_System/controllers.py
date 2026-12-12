import re
from flask import request, jsonify
from sqlalchemy import or_
from extensions import db
from models import Contact

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+?\d{7,15}$")
TYPES = ["personal", "professional"]


def error(message, status):
    return jsonify({"error": message}), status


def clean_phone(value):
    """Remove spaces, dashes and brackets: '98765 43210' becomes '9876543210'."""
    return re.sub(r"[\s\-()]", "", value)


def validate(data, partial=False):
    """Check the incoming data and return a list of problems."""
    errors = []
    if not partial or "name" in data:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append("name is required and must be text")
    if not partial or "email" in data:
        email = data.get("email")
        if not isinstance(email, str) or not EMAIL_RE.match(email.strip()):
            errors.append("a valid email is required")
    if not partial or "phone" in data:
        phone = data.get("phone")
        if not isinstance(phone, str) or not PHONE_RE.match(clean_phone(phone)):
            errors.append("phone must have 7 to 15 digits (a leading + is allowed)")
    if "contact_type" in data and data["contact_type"] not in TYPES:
        errors.append("contact_type must be 'personal' or 'professional'")
    return errors


def find_duplicate(email, phone, exclude_id=None):
    """Look for another contact with the same email or phone."""
    query = Contact.query.filter(or_(Contact.email == email,
                                     Contact.phone == phone))
    if exclude_id:
        query = query.filter(Contact.id != exclude_id)
    return query.first()


def duplicate_message(duplicate, email):
    field = "email" if duplicate.email == email else "phone number"
    return f"A contact with this {field} already exists"


# ---------- Add ----------
def create_contact():
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate(data)
    if errors:
        return jsonify({"errors": errors}), 400

    email = data["email"].strip().lower()
    phone = clean_phone(data["phone"])
    duplicate = find_duplicate(email, phone)
    if duplicate:
        return error(duplicate_message(duplicate, email), 409)

    contact = Contact(
        name=data["name"].strip(),
        email=email,
        phone=phone,
        address=data.get("address"),
        company=data.get("company"),
        contact_type=data.get("contact_type", "personal"),
    )
    db.session.add(contact)
    db.session.commit()
    return jsonify(contact.to_dict()), 201


# ---------- List: search, sort, pagination ----------
def list_contacts():
    query = Contact.query

    # One box searching name, email and phone together: ?search=ravi
    search = request.args.get("search")
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Contact.name.ilike(like),
                                 Contact.email.ilike(like),
                                 Contact.phone.ilike(like)))

    # Or search one field: ?name=ra   ?email=gmail   ?phone=98765
    for field in ["name", "email", "phone", "company", "contact_type"]:
        value = request.args.get(field)
        if value:
            query = query.filter(getattr(Contact, field).ilike(f"%{value}%"))

    sort_by = request.args.get("sort_by", "id")
    if sort_by not in ["id", "name", "email", "company", "created_at"]:
        sort_by = "id"
    column = getattr(Contact, sort_by)
    order = request.args.get("order", "asc")
    query = query.order_by(column.desc() if order == "desc" else column.asc())

    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 100)
    result = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "contacts": [c.to_dict() for c in result.items],
        "page": result.page, "per_page": per_page,
        "total": result.total, "pages": result.pages,
    })


# ---------- Get one ----------
def get_contact(contact_id):
    contact = db.session.get(Contact, contact_id)
    if not contact:
        return error("Contact not found", 404)
    return jsonify(contact.to_dict())


# ---------- Update ----------
def update_contact(contact_id):
    contact = db.session.get(Contact, contact_id)
    if not contact:
        return error("Contact not found", 404)
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate(data, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400

    email = data["email"].strip().lower() if "email" in data else contact.email
    phone = clean_phone(data["phone"]) if "phone" in data else contact.phone
    duplicate = find_duplicate(email, phone, exclude_id=contact.id)
    if duplicate:
        return error(duplicate_message(duplicate, email), 409)

    contact.name = data["name"].strip() if "name" in data else contact.name
    contact.email = email
    contact.phone = phone
    contact.address = data.get("address", contact.address)
    contact.company = data.get("company", contact.company)
    contact.contact_type = data.get("contact_type", contact.contact_type)
    db.session.commit()
    return jsonify(contact.to_dict())


# ---------- Delete ----------
def delete_contact(contact_id):
    contact = db.session.get(Contact, contact_id)
    if not contact:
        return error("Contact not found", 404)
    db.session.delete(contact)
    db.session.commit()
    return jsonify({"message": "Contact deleted"})
