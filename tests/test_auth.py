from app.models import User

def test_registration_creates_hashed_student(client):
    response=client.post('/api/auth/register',json={"full_name":"New Learner","email":"new@example.test","student_id":"N-001","department":"Science","academic_year":"Year 1","password":"NewPassword123!","confirm_password":"NewPassword123!","terms":True})
    assert response.status_code==201
    assert response.json["success"] is True
    user=User.query.filter_by(email="new@example.test").first()
    assert user.role=="student" and user.password_hash!="NewPassword123!" and user.check_password("NewPassword123!")

def test_registration_rejects_mismatch(client):
    response=client.post('/api/auth/register',json={"full_name":"New Learner","email":"new@example.test","student_id":"N-001","department":"Science","academic_year":"Year 1","password":"NewPassword123!","confirm_password":"NotTheSame123!","terms":True})
    assert response.status_code==400 and response.json["error"]=="PASSWORD_MISMATCH"

def test_login_logout_and_invalid_credentials(client):
    bad=client.post('/api/auth/login',json={"email":"student@test.local","password":"wrong"})
    assert bad.status_code==401 and bad.json["error"]=="INVALID_CREDENTIALS"
    ok=client.post('/api/auth/login',json={"email":"student@test.local","password":"StudentPass123!"})
    assert ok.status_code==200 and ok.json["data"]["role"]=="student"
    assert client.get('/api/auth/me').status_code==200
    assert client.post('/api/auth/logout',json={}).status_code==200
    assert client.get('/api/auth/me').status_code==401

def test_password_change(client,login_as):
    login_as("student@test.local","StudentPass123!")
    response=client.post('/api/auth/change-password',json={"current_password":"StudentPass123!","new_password":"ChangedPass123!"})
    assert response.status_code==200
    assert client.post('/api/auth/login',json={"email":"student@test.local","password":"ChangedPass123!"}).status_code==200

def test_html_logout_post(client,login_as):
    login_as("student@test.local","StudentPass123!")
    response=client.post('/logout',follow_redirects=True)
    assert response.status_code==200
    assert client.get('/api/auth/me').status_code==401
