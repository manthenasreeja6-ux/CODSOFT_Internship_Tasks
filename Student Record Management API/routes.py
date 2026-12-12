from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from extensions import db
from models import Student, Course, Enrollment

api = Blueprint("api", __name__)


# ---------- Helpers ----------
def error(message, status):
    return jsonify({"error": message}), status


def paginated(query, key):
    """Return one page of results plus page info."""
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 100)
    result = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        key: [item.to_dict() for item in result.items],
        "page": result.page, "per_page": per_page,
        "total": result.total, "pages": result.pages,
    })


def apply_sort(query, model, allowed):
    sort_by = request.args.get("sort_by", "id")
    order = request.args.get("order", "asc")
    if sort_by not in allowed:
        sort_by = "id"
    column = getattr(model, sort_by)
    return query.order_by(column.desc() if order == "desc" else column.asc())


# ---------- Validation ----------
def validate_student(data, partial=False):
    errors = []
    if not partial or "name" in data:
        if not isinstance(data.get("name"), str) or not data["name"].strip():
            errors.append("name is required and must be text")
    if not partial or "email" in data:
        email = data.get("email")
        if not isinstance(email, str) or "@" not in email or "." not in email:
            errors.append("a valid email is required")
    if "age" in data:
        age = data["age"]
        if not isinstance(age, int) or not 5 <= age <= 100:
            errors.append("age must be a whole number between 5 and 100")
    return errors


def validate_course(data, partial=False):
    errors = []
    if not partial or "code" in data:
        if not isinstance(data.get("code"), str) or not data["code"].strip():
            errors.append("code is required")
    if not partial or "title" in data:
        if not isinstance(data.get("title"), str) or not data["title"].strip():
            errors.append("title is required")
    if "credits" in data:
        if not isinstance(data["credits"], int) or not 1 <= data["credits"] <= 10:
            errors.append("credits must be a whole number between 1 and 10")
    return errors


# ---------- Students ----------
@api.route("/students", methods=["POST"])
def create_student():
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate_student(data)
    if errors:
        return jsonify({"errors": errors}), 400
    if Student.query.filter_by(email=data["email"]).first():
        return error("A student with this email already exists", 409)
    student = Student(name=data["name"].strip(), email=data["email"],
                      age=data.get("age"))
    db.session.add(student)
    db.session.commit()
    return jsonify(student.to_dict()), 201


@api.route("/students", methods=["GET"])
def list_students():
    query = Student.query
    search = request.args.get("search")           # ?search=ravi
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Student.name.ilike(like),
                                 Student.email.ilike(like)))
    min_age = request.args.get("min_age", type=int)   # ?min_age=18
    if min_age is not None:
        query = query.filter(Student.age >= min_age)
    query = apply_sort(query, Student, ["id", "name", "email", "age"])
    return paginated(query, "students")


@api.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return error("Student not found", 404)
    return jsonify(student.to_dict())


@api.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return error("Student not found", 404)
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate_student(data, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400
    if "email" in data and data["email"] != student.email:
        if Student.query.filter_by(email=data["email"]).first():
            return error("A student with this email already exists", 409)
    student.name = data.get("name", student.name)
    student.email = data.get("email", student.email)
    student.age = data.get("age", student.age)
    db.session.commit()
    return jsonify(student.to_dict())


@api.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return error("Student not found", 404)
    db.session.delete(student)
    db.session.commit()
    return jsonify({"message": "Student deleted"})


# ---------- Courses ----------
@api.route("/courses", methods=["POST"])
def create_course():
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate_course(data)
    if errors:
        return jsonify({"errors": errors}), 400
    if Course.query.filter_by(code=data["code"]).first():
        return error("A course with this code already exists", 409)
    course = Course(code=data["code"].strip(), title=data["title"].strip(),
                    credits=data.get("credits", 3))
    db.session.add(course)
    db.session.commit()
    return jsonify(course.to_dict()), 201


@api.route("/courses", methods=["GET"])
def list_courses():
    query = Course.query
    search = request.args.get("search")
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Course.title.ilike(like),
                                 Course.code.ilike(like)))
    query = apply_sort(query, Course, ["id", "code", "title", "credits"])
    return paginated(query, "courses")


@api.route("/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return error("Course not found", 404)
    return jsonify(course.to_dict())


@api.route("/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return error("Course not found", 404)
    data = request.get_json(silent=True)
    if not data:
        return error("Request body must be valid JSON", 400)
    errors = validate_course(data, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400
    course.code = data.get("code", course.code)
    course.title = data.get("title", course.title)
    course.credits = data.get("credits", course.credits)
    db.session.commit()
    return jsonify(course.to_dict())


@api.route("/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return error("Course not found", 404)
    db.session.delete(course)
    db.session.commit()
    return jsonify({"message": "Course deleted"})


# ---------- Enrollments ----------
@api.route("/enrollments", methods=["POST"])
def enroll():
    data = request.get_json(silent=True) or {}
    student_id, course_id = data.get("student_id"), data.get("course_id")
    if not isinstance(student_id, int) or not isinstance(course_id, int):
        return error("student_id and course_id must be whole numbers", 400)
    if not db.session.get(Student, student_id):
        return error("Student not found", 404)
    if not db.session.get(Course, course_id):
        return error("Course not found", 404)
    if Enrollment.query.filter_by(student_id=student_id, course_id=course_id).first():
        return error("Student is already enrolled in this course", 409)
    enrollment = Enrollment(student_id=student_id, course_id=course_id)
    db.session.add(enrollment)
    db.session.commit()
    return jsonify(enrollment.to_dict()), 201


@api.route("/enrollments", methods=["GET"])
def list_enrollments():
    query = Enrollment.query
    student_id = request.args.get("student_id", type=int)
    course_id = request.args.get("course_id", type=int)
    if student_id:
        query = query.filter_by(student_id=student_id)
    if course_id:
        query = query.filter_by(course_id=course_id)
    return paginated(query.order_by(Enrollment.id), "enrollments")


@api.route("/enrollments/<int:enrollment_id>", methods=["PUT"])
def update_enrollment(enrollment_id):
    enrollment = db.session.get(Enrollment, enrollment_id)
    if not enrollment:
        return error("Enrollment not found", 404)
    data = request.get_json(silent=True) or {}
    grade = data.get("grade")
    if not isinstance(grade, str) or len(grade) > 2:
        return error("grade must be text of at most 2 characters, e.g. 'A'", 400)
    enrollment.grade = grade
    db.session.commit()
    return jsonify(enrollment.to_dict())


@api.route("/enrollments/<int:enrollment_id>", methods=["DELETE"])
def delete_enrollment(enrollment_id):
    enrollment = db.session.get(Enrollment, enrollment_id)
    if not enrollment:
        return error("Enrollment not found", 404)
    db.session.delete(enrollment)
    db.session.commit()
    return jsonify({"message": "Enrollment deleted"})
