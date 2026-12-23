from app import create_app
from app.config import TestConfig

def test_lab_routes_are_not_registered_by_default(client):
    assert client.get('/lab/').status_code==404

def test_lab_routes_only_exist_when_enabled(tmp_path):
    class LabTestConfig(TestConfig):
        PENTEST_LAB_MODE=True
    app=create_app(LabTestConfig)
    app.instance_path=str(tmp_path)
    with app.test_client() as client:
        response=client.get('/lab/idor/1001')
        assert response.status_code==200
        assert response.json["record"]["record"]=="LAB-ONLY-ALPHA"
        assert response.headers["X-Pentest-Lab-Warning"]
        assert client.get('/lab/idor/1002').json["record"]["record"]=="LAB-ONLY-BETA"
        assert client.get('/lab/secure/sql?q=Synthetic').status_code==200
