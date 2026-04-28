from flask import Flask, jsonify, request
from flask_cors import CORS
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

from models import db
db.init_app(app)

with app.app_context():
    db.create_all()

from routes import characters_bp, practice_bp

app.register_blueprint(characters_bp)
app.register_blueprint(practice_bp)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': '字帖生成器服务运行中'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
