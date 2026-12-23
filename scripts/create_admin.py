import getpass, os
from app.extensions import db
from app.models import User

def create_admin():
    email=os.getenv("ADMIN_EMAIL", "").strip().lower() or input("Administrator email: ").strip().lower()
    password=os.getenv("ADMIN_PASSWORD", "") or getpass.getpass("Administrator password (10+ characters): ")
    name=os.getenv("ADMIN_NAME", "University Administrator").strip()
    if len(password) < 10: raise SystemExit("Password must contain at least 10 characters.")
    if "@" not in email or len(email) > 254: raise SystemExit("Enter a valid email address.")
    existing=User.query.filter_by(email=email).first()
    if existing:
        if existing.role == "admin": print("Administrator already exists."); return
        raise SystemExit("That email belongs to a student account; choose another address.")
    user=User(full_name=name,email=email,role="admin",is_active=True); user.set_password(password)
    db.session.add(user); db.session.commit()
    print(f"Administrator account created for {email}.")
