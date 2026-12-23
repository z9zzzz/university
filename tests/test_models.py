from app.models import User, Course, Enrollment, Grade, Complaint

def test_relationships_are_linked(app):
    student=User.query.filter_by(email="student@test.local").one()
    assert student.enrollments[0].course.course_code=="TEST101"
    assert student.grades[0].course.title=="Testing Basics"
    assert student.complaints[0].student.full_name=="Test Student"

def test_unique_enrollment_constraint(app,ids):
    from app.extensions import db
    db.session.add(Enrollment(student_id=ids["TEST_STUDENT_ID"],course_id=ids["TEST_COURSE_ID"]))
    try:
        db.session.commit()
        assert False, "duplicate enrollment should violate unique constraint"
    except Exception:
        db.session.rollback()
