from extensions import db


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    age = db.Column(db.Integer)
    # If a student is deleted, their enrollments are deleted too
    enrollments = db.relationship("Enrollment", backref="student",
                                  cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "name": self.name,
                "email": self.email, "age": self.age}


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, default=3)
    enrollments = db.relationship("Enrollment", backref="course",
                                  cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "code": self.code,
                "title": self.title, "credits": self.credits}


class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    grade = db.Column(db.String(2))
    # A student can't enroll in the same course twice
    __table_args__ = (db.UniqueConstraint("student_id", "course_id"),)

    def to_dict(self):
        return {"id": self.id, "student_id": self.student_id,
                "course_id": self.course_id, "grade": self.grade}
    
