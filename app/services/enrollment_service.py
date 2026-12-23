from app.extensions import db
from app.models import Enrollment, Course

class EnrollmentError(ValueError): pass

def enroll_student(student_id: int, course_id: int) -> Enrollment:
    course=db.session.get(Course, course_id)
    if not course or not course.is_active: raise EnrollmentError("Course not found")
    if Enrollment.query.filter_by(student_id=student_id, course_id=course_id).first(): raise EnrollmentError("Already enrolled")
    if Enrollment.query.filter_by(course_id=course_id, status="enrolled").count() >= course.capacity: raise EnrollmentError("Course is full")
    item=Enrollment(student_id=student_id, course_id=course_id)
    db.session.add(item); db.session.commit()
    return item
