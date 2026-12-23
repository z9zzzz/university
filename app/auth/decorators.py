from functools import wraps
from flask import jsonify
from flask_login import current_user

def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                if __import__('flask').request.path.startswith('/api/'):
                    return jsonify(success=False, message='Authentication required', error='UNAUTHORIZED'), 401
                return __import__('flask').redirect(__import__('flask').url_for('auth.login_page'))
            if not current_user.is_active:
                return jsonify(success=False, message='Account is inactive', error='ACCOUNT_INACTIVE'), 403
            if current_user.role != role:
                return jsonify(success=False, message='Insufficient permissions', error='FORBIDDEN'), 403
            return view(*args, **kwargs)
        return wrapped
    return decorator

admin_required = role_required('admin')
student_required = role_required('student')
