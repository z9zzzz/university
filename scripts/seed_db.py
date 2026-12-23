import os
from app.extensions import db
from app.models import User, Course, Enrollment, Grade, Complaint, Announcement

def to_letter(value):
    return "A" if value >= 90 else "B" if value >= 80 else "C" if value >= 70 else "D" if value >= 60 else "F"

def seed():
    # Never overwrites an existing local dataset.
    if Course.query.count() or User.query.filter_by(role="student").count():
        print("Seed skipped: data already exists.")
        return
    admin_email=os.getenv("ADMIN_EMAIL", "").strip().lower()
    admin_password=os.getenv("ADMIN_PASSWORD", "")
    admin=None
    if admin_email and admin_password:
        admin=User.query.filter_by(email=admin_email).first()
        if admin is None:
            admin=User(full_name=os.getenv("ADMIN_NAME", "University Administrator"), email=admin_email, role="admin")
            admin.set_password(admin_password); db.session.add(admin)
        elif admin.role != "admin":
            print("Administrator seed skipped: ADMIN_EMAIL is already used by a non-admin account.")
            admin=None
    departments=["Computer Science","Engineering","Business","Arts","Science"]
    students=[]
    for n in range(1, 11):
        u=User(full_name=f"Student {n:02d}", email=f"student{n:02d}@northstar.local", student_id=f"NSU-{2026+n:04d}",
            role="student", department=departments[(n-1)%len(departments)], academic_year=f"Year {(n-1)%4+1}", profile_image="/static/images/avatar.svg")
        u.set_password("Student123!"); db.session.add(u); students.append(u)
    course_data=[("CS101","Programming Foundations","Computer Science","Dr. Lina Haddad"),("CS205","Data Structures","Computer Science","Prof. Omar Khalil"),
      ("CS310","Web Application Security","Computer Science","Dr. Maya Saleh"),("ENG110","Design Thinking","Engineering","Prof. Samir Nasser"),
      ("ENG230","Renewable Energy Systems","Engineering","Dr. Nour Faris"),("BUS120","Principles of Management","Business","Prof. Rami Saad"),
      ("BUS240","Business Analytics","Business","Dr. Hala Mansour"),("ART105","Visual Communication","Arts","Prof. Dana Issa"),
      ("SCI150","Applied Statistics","Science","Dr. Tarek Amin"),("SCI260","Environmental Studies","Science","Prof. Yasmin Adel")]
    courses=[]
    for code,title,dept,instructor in course_data:
        c=Course(course_code=code,title=title,description=f"An engaging introduction to {title.lower()} with practical projects, guided seminars, and collaborative learning.",
            department=dept,credit_hours=3,instructor=instructor,capacity=36,image="/static/images/classroom.jpg")
        db.session.add(c); courses.append(c)
    db.session.flush()
    for i, student in enumerate(students):
        for offset in range(3):
            db.session.add(Enrollment(student=student,course=courses[(i+offset)%len(courses)]))
        value=78.0+(i%5)*4
        db.session.add(Grade(student=student,course=courses[i%len(courses)],grade_value=value,letter_grade=to_letter(value),semester="Fall",academic_year="2026-2027",comments="Synthetic example grade"))
        db.session.add(Complaint(student=student,subject="Library access question",message="I would appreciate help with a library resource access question.",category="Facilities",status="open" if i%2==0 else "in_progress"))
    for i in range(3):
        db.session.add(Announcement(title=["Welcome to the new semester","Course registration is open","Library hours updated"][i],
          content=["We are delighted to welcome our learning community to a new semester. Explore your dashboard for important resources.","Course enrollment is now available. Please review course capacity and prerequisites before registering.","The main library is open from 8:00 AM to 10:00 PM on weekdays this term."][i],
          author=admin,target_audience="all",is_published=True))
    db.session.commit()
    print("Inserted 10 synthetic students, 10 courses, enrollments, grades, complaints and announcements.")
    if not admin:
        print("No administrator was created. Set ADMIN_EMAIL and ADMIN_PASSWORD in .env and run create-admin.")
