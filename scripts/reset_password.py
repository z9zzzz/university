import getpass
from app.extensions import db
from app.models import User

def reset_password():
    email=input("Account email to reset: ").strip().lower()
    user=User.query.filter_by(email=email).first()
    if not user:
        raise SystemExit("No matching local account was found.")
    first=getpass.getpass("New password (10+ characters): ")
    second=getpass.getpass("Confirm new password: ")
    if len(first)<10: raise SystemExit("Password must contain at least 10 characters.")
    if first!=second: raise SystemExit("Passwords do not match.")
    user.set_password(first); db.session.commit()
    print("Password updated. The account owner can sign in with the new password.")
