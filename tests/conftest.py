import pytest
from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import User, Course, Enrollment, Grade, Complaint, Announcement

@pytest.fixture()
def app():
    app=create_app(TestConfig)
    with app.app_context():
        db.create_all()
        admin=User(full_name="Test Admin",email="admin@test.local",role="admin"); admin.set_password("AdminPass123!")
        student=User(full_name="Test Student",email="student@test.local",student_id="T-100",role="student",department="Science",academic_year="Year 1"); student.set_password("StudentPass123!")
        other=User(full_name="Other Student",email="other@test.local",student_id="T-200",role="student"); other.set_password("OtherPass123!")
        course=Course(course_code="TEST101",title="Testing Basics",department="Science",instructor="Dr. Test",capacity=2)
        db.session.add_all([admin,student,other,course]); db.session.commit()
        db.session.add(Enrollment(student_id=student.id,course_id=course.id)); db.session.commit()
        db.session.add(Grade(student_id=student.id,course_id=course.id,grade_value=88,letter_grade="B",semester="Fall",academic_year="2026-2027"))
        db.session.add(Complaint(student_id=student.id,subject="Test request",message="A sample support request body.",category="General")); db.session.commit()
        db.session.add(Announcement(title="Test update",content="Synthetic announcement for page tests.",author_id=admin.id,target_audience="all",is_published=True)); db.session.commit()
        app.config["TEST_ADMIN_ID"]=admin.id; app.config["TEST_STUDENT_ID"]=student.id; app.config["TEST_OTHER_ID"]=other.id; app.config["TEST_COURSE_ID"]=course.id
        yield app
        db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app): return app.test_client()

@pytest.fixture()
def ids(app): return {k:app.config[k] for k in ("TEST_ADMIN_ID","TEST_STUDENT_ID","TEST_OTHER_ID","TEST_COURSE_ID")}

@pytest.fixture()
def login_as(client):
    def login(email,password):
        with client.session_transaction() as session: session.clear()
        return client.post('/api/auth/login',json={"email":email,"password":password})
    return login
