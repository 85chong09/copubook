from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

jwt = JWTManager(app)

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token已过期'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'error': '无效的Token'}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({'error': '缺少Token'}), 401

@jwt.revoked_token_loader
def revoked_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token已被撤销'}), 401

from models import db
db.init_app(app)

with app.app_context():
    db.create_all()

from routes import characters_bp, practice_bp, auth_bp, favorites_bp, history_bp

app.register_blueprint(characters_bp)
app.register_blueprint(practice_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(favorites_bp)
app.register_blueprint(history_bp)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': '字帖生成器服务运行中'})

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': '请求参数错误'}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_server_error(error):
    import traceback
    error_details = traceback.format_exc()
    print(f"500 Error: {error_details}")
    return jsonify({
        'error': '服务器内部错误',
        'details': str(error)
    }), 500

@app.errorhandler(Exception)
def handle_exception(e):
    import traceback
    error_details = traceback.format_exc()
    print(f"Unhandled Exception: {error_details}")
    return jsonify({
        'error': '服务器内部错误',
        'details': str(e)
    }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
