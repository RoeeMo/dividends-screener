from flask import jsonify

def success_response(data, message=None, status_code=200):
    """Standard success response format"""
    response = {
        "status": "success",
        "data": data
    }
    
    if message:
        response["message"] = message
        
    return jsonify(response), status_code

def error_response(message, status_code=500):
    """Standard error response format"""
    response = {
        "status": "error",
        "message": message
    }
    
    return jsonify(response), status_code