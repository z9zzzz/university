def test_health_and_public_catalog(client):
    health=client.get('/api/health')
    assert health.status_code==200 and health.json["success"] is True and health.json["data"]["status"]=="ok"
    assert len(client.get('/api/courses').json["data"]["items"])==1
    assert client.get('/api/courses/999').status_code==404

def test_contact_message(client):
    response=client.post('/api/contact',json={"name":"Visitor","email":"visitor@example.test","subject":"Question","message":"Could you share campus hours?"})
    assert response.status_code==201 and response.json["success"] is True

def test_security_headers(client):
    response=client.get('/api/health')
    assert response.headers["X-Content-Type-Options"]=="nosniff"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]

def test_private_pages_disable_caching(client,login_as):
    login_as("student@test.local","StudentPass123!")
    response=client.get('/student/')
    assert response.status_code==200 and response.headers["Cache-Control"]=="no-store, private"
