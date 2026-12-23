from app import create_app
from app.config import TestConfig
from app.extensions import db

def test_csrf_rejects_state_changing_request_without_token():
    class CsrfConfig(TestConfig):
        WTF_CSRF_ENABLED=True
    app=create_app(CsrfConfig)
    with app.app_context(): db.create_all()
    with app.test_client() as client:
        response=client.post('/api/contact',json={"name":"Visitor","email":"x@example.test","subject":"Hello","message":"This is a test message."})
        assert response.status_code==400
    with app.app_context(): db.drop_all()

def test_lab_disabled_in_normal_config():
    app=create_app(TestConfig)
    assert app.config["PENTEST_LAB_MODE"] is False
    assert not any(rule.rule.startswith('/lab') for rule in app.url_map.iter_rules())
