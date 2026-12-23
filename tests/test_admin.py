def test_student_is_forbidden_from_admin_routes(client,login_as):
    login_as("student@test.local","StudentPass123!")
    assert client.get('/api/admin/dashboard').status_code==403
    assert client.get('/admin/').status_code==403

def test_admin_dashboard_and_course_crud(client,login_as):
    login_as("admin@test.local","AdminPass123!")
    assert client.get('/api/admin/dashboard').json["data"]["students"]==2
    created=client.post('/api/admin/courses',json={"course_code":"CS900","title":"Secure Flask","department":"Computer Science","instructor":"Dr. Secure","credit_hours":3,"capacity":25})
    assert created.status_code==201
    cid=created.json["data"]["id"]
    assert client.patch(f'/api/admin/courses/{cid}',json={"title":"Secure Flask Updated"}).json["data"]["title"]=="Secure Flask Updated"
    assert client.delete(f'/api/admin/courses/{cid}').status_code==200

def test_admin_assign_grade_and_update_complaint(client,login_as,ids):
    login_as("admin@test.local","AdminPass123!")
    response=client.post('/api/admin/grades',json={"student_id":ids["TEST_STUDENT_ID"],"course_id":ids["TEST_COURSE_ID"],"grade_value":91,"semester":"Spring","academic_year":"2027-2028"})
    assert response.status_code==201 and response.json["data"]["letter_grade"]=="A"
    complaint=client.get('/api/admin/complaints').json["data"]["items"][0]
    updated=client.patch(f'/api/admin/complaints/{complaint["id"]}',json={"status":"resolved","admin_response":"Resolved locally."})
    assert updated.status_code==200 and updated.json["data"]["status"]=="resolved"

def test_admin_can_toggle_student_account(client,login_as,ids):
    login_as("admin@test.local","AdminPass123!")
    result=client.patch(f'/api/admin/students/{ids["TEST_STUDENT_ID"]}',json={"is_active":False})
    assert result.status_code==200 and result.json["data"]["is_active"] is False

def test_remaining_admin_api_endpoints(client,login_as,ids):
    login_as("admin@test.local","AdminPass123!")
    assert client.get('/api/admin/students?q=Test').status_code==200
    assert client.get(f'/api/admin/students/{ids["TEST_STUDENT_ID"]}').status_code==200
    assert client.patch(f'/api/admin/students/{ids["TEST_STUDENT_ID"]}',json={"academic_year":"Year 2"}).status_code==200
    assert client.get('/api/admin/courses').status_code==200
    assert client.get('/api/admin/enrollments').status_code==200
    grade=client.get('/api/admin/grades').json["data"]["items"][0]
    assert client.patch(f'/api/admin/grades/{grade["id"]}',json={"grade_value":89}).status_code==200
    assert client.get('/api/admin/complaints').status_code==200
    complaint=client.get('/api/admin/complaints').json["data"]["items"][0]
    assert client.get(f'/api/admin/complaints/{complaint["id"]}').status_code==200
    assert client.get('/api/admin/announcements').status_code==200
    created=client.post('/api/admin/announcements',json={"title":"Local update","content":"A test announcement for the API.","target_audience":"students","is_published":False})
    assert created.status_code==201
    aid=created.json["data"]["id"]
    assert client.patch(f'/api/admin/announcements/{aid}',json={"is_published":True}).status_code==200
    assert client.delete(f'/api/admin/announcements/{aid}').status_code==200
    client.post('/api/contact',json={"name":"Visitor","email":"v@example.test","subject":"Question","message":"A question for admin inbox."})
    assert client.get('/api/admin/contact-messages').status_code==200
    mid=client.get('/api/admin/contact-messages').json["data"]["items"][0]["id"]
    assert client.patch(f'/api/admin/contact-messages/{mid}',json={"status":"reviewed"}).status_code==200
