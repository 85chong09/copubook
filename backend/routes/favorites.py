from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Favorite, Character

bp = Blueprint('favorites', __name__)

@bp.route('/api/favorites', methods=['GET'])
@jwt_required()
def get_favorites():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = db.session.query(Favorite, Character).join(
        Character, Favorite.character_id == Character.id
    ).filter(
        Favorite.user_id == user_id
    ).order_by(Favorite.created_at.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    favorites = []
    for fav, char in pagination.items:
        favorites.append({
            'id': fav.id,
            'character': {
                'id': char.id,
                'char': char.char,
                'pinyin': char.pinyin,
                'stroke_count': char.stroke_count
            },
            'created_at': fav.created_at.isoformat() if fav.created_at else None
        })
    
    return jsonify({
        'favorites': favorites,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    }), 200

@bp.route('/api/favorites/<int:char_id>', methods=['GET'])
@jwt_required()
def check_favorite(char_id):
    user_id = int(get_jwt_identity())
    
    favorite = Favorite.query.filter_by(
        user_id=user_id,
        character_id=char_id
    ).first()
    
    return jsonify({
        'is_favorite': favorite is not None,
        'character_id': char_id
    }), 200

@bp.route('/api/favorites', methods=['POST'])
@jwt_required()
def add_favorite():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or 'character_id' not in data:
        return jsonify({'error': '请提供要收藏的汉字ID'}), 400
    
    character_id = data['character_id']
    
    character = Character.query.get(character_id)
    if not character:
        return jsonify({'error': '汉字不存在'}), 404
    
    existing = Favorite.query.filter_by(
        user_id=user_id,
        character_id=character_id
    ).first()
    
    if existing:
        return jsonify({
            'message': '该汉字已在收藏夹中',
            'favorite': {
                'id': existing.id,
                'character': {
                    'id': character.id,
                    'char': character.char,
                    'pinyin': character.pinyin,
                    'stroke_count': character.stroke_count
                },
                'created_at': existing.created_at.isoformat() if existing.created_at else None
            }
        }), 200
    
    favorite = Favorite(user_id=user_id, character_id=character_id)
    db.session.add(favorite)
    db.session.commit()
    
    return jsonify({
        'message': '收藏成功',
        'favorite': {
            'id': favorite.id,
            'character': {
                'id': character.id,
                'char': character.char,
                'pinyin': character.pinyin,
                'stroke_count': character.stroke_count
            },
            'created_at': favorite.created_at.isoformat() if favorite.created_at else None
        }
    }), 201

@bp.route('/api/favorites/<int:char_id>', methods=['DELETE'])
@jwt_required()
def remove_favorite(char_id):
    user_id = int(get_jwt_identity())
    
    favorite = Favorite.query.filter_by(
        user_id=user_id,
        character_id=char_id
    ).first()
    
    if not favorite:
        return jsonify({'error': '该汉字不在收藏夹中'}), 404
    
    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({
        'message': '取消收藏成功',
        'character_id': char_id
    }), 200

@bp.route('/api/favorites/batch', methods=['POST'])
@jwt_required()
def batch_add_favorites():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or 'character_ids' not in data:
        return jsonify({'error': '请提供要收藏的汉字ID列表'}), 400
    
    character_ids = data['character_ids']
    
    if not isinstance(character_ids, list) or len(character_ids) == 0:
        return jsonify({'error': '请提供有效的汉字ID列表'}), 400
    
    added = []
    already_exists = []
    not_found = []
    
    for char_id in character_ids:
        character = Character.query.get(char_id)
        if not character:
            not_found.append(char_id)
            continue
        
        existing = Favorite.query.filter_by(
            user_id=user_id,
            character_id=char_id
        ).first()
        
        if existing:
            already_exists.append(char_id)
            continue
        
        favorite = Favorite(user_id=user_id, character_id=char_id)
        db.session.add(favorite)
        added.append(char_id)
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功添加 {len(added)} 个收藏',
        'added': added,
        'already_exists': already_exists,
        'not_found': not_found
    }), 200

@bp.route('/api/favorites/batch', methods=['DELETE'])
@jwt_required()
def batch_remove_favorites():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or 'character_ids' not in data:
        return jsonify({'error': '请提供要取消收藏的汉字ID列表'}), 400
    
    character_ids = data['character_ids']
    
    if not isinstance(character_ids, list) or len(character_ids) == 0:
        return jsonify({'error': '请提供有效的汉字ID列表'}), 400
    
    deleted_count = Favorite.query.filter(
        Favorite.user_id == user_id,
        Favorite.character_id.in_(character_ids)
    ).delete(synchronize_session=False)
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功取消 {deleted_count} 个收藏',
        'deleted_count': deleted_count
    }), 200