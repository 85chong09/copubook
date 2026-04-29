from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from models import db, User
from datetime import timedelta
import re

bp = Blueprint('auth', __name__)

def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def is_valid_username(username):
    pattern = r'^[a-zA-Z0-9_\u4e00-\u9fa5]{3,20}$'
    return re.match(pattern, username) is not None

@bp.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供注册信息'}), 400
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if not username or not email or not password:
        return jsonify({'error': '用户名、邮箱和密码不能为空'}), 400
    
    if not is_valid_username(username):
        return jsonify({'error': '用户名格式不正确，应为3-20个字符，可包含字母、数字、下划线和中文'}), 400
    
    if not is_valid_email(email):
        return jsonify({'error': '邮箱格式不正确'}), 400
    
    if len(password) < 6:
        return jsonify({'error': '密码长度不能少于6位'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'error': '邮箱已被注册'}), 400
    
    user = User(username=username, email=email)
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(
        identity=str(user.id),
        expires_delta=timedelta(days=7)
    )
    
    return jsonify({
        'message': '注册成功',
        'user': user.to_dict(),
        'access_token': access_token
    }), 201

@bp.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供登录信息'}), 400
    
    login_identifier = data.get('login_identifier', '').strip()
    password = data.get('password', '')
    
    if not login_identifier or not password:
        return jsonify({'error': '请输入用户名/邮箱和密码'}), 400
    
    user = None
    if is_valid_email(login_identifier):
        user = User.query.filter_by(email=login_identifier).first()
    else:
        user = User.query.filter_by(username=login_identifier).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': '用户名/邮箱或密码错误'}), 401
    
    access_token = create_access_token(
        identity=str(user.id),
        expires_delta=timedelta(days=7)
    )
    
    return jsonify({
        'message': '登录成功',
        'user': user.to_dict(),
        'access_token': access_token
    }), 200

@bp.route('/api/auth/logout', methods=['POST'])
@jwt_required()
def logout():
    return jsonify({
        'message': '登出成功'
    }), 200

@bp.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({
        'user': user.to_dict()
    }), 200

@bp.route('/api/auth/me', methods=['PUT'])
@jwt_required()
def update_current_user():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供更新信息'}), 400
    
    if 'username' in data:
        new_username = data['username'].strip()
        if not is_valid_username(new_username):
            return jsonify({'error': '用户名格式不正确'}), 400
        
        existing_user = User.query.filter_by(username=new_username).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({'error': '用户名已存在'}), 400
        
        user.username = new_username
    
    if 'email' in data:
        new_email = data['email'].strip()
        if not is_valid_email(new_email):
            return jsonify({'error': '邮箱格式不正确'}), 400
        
        existing_user = User.query.filter_by(email=new_email).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({'error': '邮箱已被使用'}), 400
        
        user.email = new_email
    
    if 'password' in data:
        new_password = data['password']
        if len(new_password) < 6:
            return jsonify({'error': '密码长度不能少于6位'}), 400
        
        user.set_password(new_password)
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'user': user.to_dict()
    }), 200

@bp.route('/api/auth/check-username', methods=['GET'])
def check_username():
    username = request.args.get('username', '').strip()
    
    if not username:
        return jsonify({'error': '请提供用户名'}), 400
    
    existing = User.query.filter_by(username=username).first()
    
    return jsonify({
        'available': existing is None,
        'username': username
    }), 200

@bp.route('/api/auth/check-email', methods=['GET'])
def check_email():
    email = request.args.get('email', '').strip()
    
    if not email:
        return jsonify({'error': '请提供邮箱'}), 400
    
    if not is_valid_email(email):
        return jsonify({'error': '邮箱格式不正确'}), 400
    
    existing = User.query.filter_by(email=email).first()
    
    return jsonify({
        'available': existing is None,
        'email': email
    }), 200