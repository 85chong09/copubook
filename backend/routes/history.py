from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, History
import json

bp = Blueprint('history', __name__)

@bp.route('/api/history', methods=['GET'])
@jwt_required()
def get_history():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    action = request.args.get('action', None, type=str)
    
    query = History.query.filter_by(user_id=user_id)
    
    if action:
        query = query.filter_by(action=action)
    
    query = query.order_by(History.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    history = []
    for item in pagination.items:
        history_item = item.to_dict()
        try:
            history_item['characters'] = json.loads(history_item['characters'])
            if history_item['config']:
                history_item['config'] = json.loads(history_item['config'])
        except (json.JSONDecodeError, TypeError):
            pass
        history.append(history_item)
    
    return jsonify({
        'history': history,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    }), 200

@bp.route('/api/history', methods=['POST'])
@jwt_required()
def add_history():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供历史记录数据'}), 400
    
    action = data.get('action', 'practice')
    characters = data.get('characters', [])
    config = data.get('config', None)
    
    if not characters:
        return jsonify({'error': '请提供汉字列表'}), 400
    
    try:
        characters_json = json.dumps(characters, ensure_ascii=False)
        config_json = json.dumps(config, ensure_ascii=False) if config else None
    except (TypeError, ValueError):
        return jsonify({'error': '数据格式不正确'}), 400
    
    history = History(
        user_id=user_id,
        action=action,
        characters=characters_json,
        config=config_json
    )
    
    db.session.add(history)
    db.session.commit()
    
    return jsonify({
        'message': '历史记录添加成功',
        'history': {
            'id': history.id,
            'user_id': history.user_id,
            'action': history.action,
            'characters': characters,
            'config': config,
            'created_at': history.created_at.isoformat() if history.created_at else None
        }
    }), 201

@bp.route('/api/history/<int:history_id>', methods=['GET'])
@jwt_required()
def get_history_item(history_id):
    user_id = int(get_jwt_identity())
    
    history = History.query.filter_by(id=history_id, user_id=user_id).first()
    
    if not history:
        return jsonify({'error': '历史记录不存在'}), 404
    
    history_item = history.to_dict()
    try:
        history_item['characters'] = json.loads(history_item['characters'])
        if history_item['config']:
            history_item['config'] = json.loads(history_item['config'])
    except (json.JSONDecodeError, TypeError):
        pass
    
    return jsonify({
        'history': history_item
    }), 200

@bp.route('/api/history/<int:history_id>', methods=['DELETE'])
@jwt_required()
def delete_history_item(history_id):
    user_id = int(get_jwt_identity())
    
    history = History.query.filter_by(id=history_id, user_id=user_id).first()
    
    if not history:
        return jsonify({'error': '历史记录不存在'}), 404
    
    db.session.delete(history)
    db.session.commit()
    
    return jsonify({
        'message': '历史记录删除成功',
        'history_id': history_id
    }), 200

@bp.route('/api/history', methods=['DELETE'])
@jwt_required()
def clear_history():
    user_id = int(get_jwt_identity())
    action = request.args.get('action', None, type=str)
    
    query = History.query.filter_by(user_id=user_id)
    
    if action:
        query = query.filter_by(action=action)
        message = f'已清除所有 {action} 类型的历史记录'
    else:
        message = '已清除所有历史记录'
    
    deleted_count = query.delete(synchronize_session=False)
    db.session.commit()
    
    return jsonify({
        'message': message,
        'deleted_count': deleted_count
    }), 200

@bp.route('/api/history/stats', methods=['GET'])
@jwt_required()
def get_history_stats():
    user_id = int(get_jwt_identity())
    
    total_count = History.query.filter_by(user_id=user_id).count()
    
    practice_count = History.query.filter_by(user_id=user_id, action='practice').count()
    
    from datetime import datetime, timedelta
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    last_seven_days_count = History.query.filter(
        History.user_id == user_id,
        History.created_at >= seven_days_ago
    ).count()
    
    return jsonify({
        'stats': {
            'total_count': total_count,
            'practice_count': practice_count,
            'last_seven_days_count': last_seven_days_count
        }
    }), 200