def test_student_pages_require_auth(client):
    assert client.get('/student/').status_code==302
    assert client.get('/api/student/me').status_code==401

def test_student_cannot_access_other_complaint(client,login_as,ids):
    login_as("student@test.local","StudentPass123!")
    own=client.get('/api/student/me/complaints').json["data"]["items"]
    assert len(own)==1
    # A different student's identifier is not accepted as a selector; their record remains invisible.
    assert client.get('/api/student/complaints/999').status_code==404

def test_enrollment_duplicate_and_ownership(client,login_as,ids):
    login_as("student@test.local","StudentPass123!")
    duplicate=client.post('/api/student/enrollments',json={"course_id":ids["TEST_COURSE_ID"]})
    assert duplicate.status_code==409 and duplicate.json["error"]=="DUPLICATE_ENROLLMENT"
    wrong=client.delete('/api/student/enrollments/999')
    assert wrong.status_code==404

def test_student_data_endpoints(client,login_as):
    login_as("student@test.local","StudentPass123!")
    assert client.get('/api/student/me/grades').json["data"]["items"][0]["grade_value"]==88
    response=client.post('/api/student/complaints',json={"subject":"New question","message":"Please help me with this university concern.","category":"General"})
    assert response.status_code==201
    assert client.patch('/api/student/me',json={"full_name":"Edited Name","role":"admin"}).status_code==200
    assert client.get('/api/auth/me').json["data"]["role"]=="student"

def test_remaining_student_api_endpoints(client,login_as,ids):
    login_as("student@test.local","StudentPass123!")
    assert client.get('/api/student/me').status_code==200
    assert client.get('/api/student/me/enrollments').status_code==200
    assert client.get('/api/student/me/grades').status_code==200
    assert client.get('/api/student/me/complaints').status_code==200
    complaint=client.get('/api/student/me/complaints').json["data"]["items"][0]
    assert client.get(f'/api/student/complaints/{complaint["id"]}').status_code==200
    assert client.post('/api/auth/forgot-password',json={"email":"student@test.local"}).status_code==200
