from flask import Flask, jsonify
from extensions import db
from routes import api

PAGE = """<!DOCTYPE html>
<html><head><title>Student API Output</title>
<style>
body{font-family:Arial;margin:30px;background:#f4f6f8}
h1{color:#1f3b73}
table{border-collapse:collapse;width:100%;margin-bottom:30px;background:white}
th,td{border:1px solid #ccc;padding:8px;text-align:left}
th{background:#1f3b73;color:white}
</style></head><body>
<h1>Student Record Management API - Output</h1>
<h2>Students</h2><table id="students"></table>
<h2>Courses</h2><table id="courses"></table>
<h2>Enrollments</h2><table id="enrollments"></table>
<script>
async function load(name, cols){
  const res = await fetch('/' + name + '?per_page=100');
  const data = await res.json();
  const table = document.getElementById(name);
  const head = table.insertRow();
  cols.forEach(c => {
    const th = document.createElement('th');
    th.textContent = c;
    head.appendChild(th);
  });
  data[name].forEach(item => {
    const row = table.insertRow();
    cols.forEach(c => { row.insertCell().textContent = item[c] ?? ''; });
  });
}
load('students', ['id','name','email','age']);
load('courses', ['id','code','title','credits']);
load('enrollments', ['id','student_id','course_id','grade']);
</script></body></html>"""


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(api)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return jsonify({
            "message": "Student Record Management API is running",
            "endpoints": ["/students", "/courses", "/enrollments", "/view"]
        })

    @app.route("/view")
    def view_all():
        return PAGE

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error"}), 500

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
