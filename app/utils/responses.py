from flask import jsonify

def success(data=None, message="Operation completed successfully", status=200):
    return jsonify(success=True, message=message, data=data if data is not None else {}), status

def failure(message="An error occurred", error="BAD_REQUEST", status=400):
    return jsonify(success=False, message=message, error=error), status
