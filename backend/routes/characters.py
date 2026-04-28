from flask import Blueprint, jsonify, request
from models import db, Character, Grade, GradeCharacter, Stroke
import random

bp = Blueprint('characters', __name__)

@bp.route('/api/grades', methods=['GET'])
def get_grades():
    grades = Grade.query.order_by(Grade.id).all()
    return jsonify([{
        'id': g.id,
        'name': g.name,
        'description': g.description,
        'character_count': len(g.character_relations)
    } for g in grades])

@bp.route('/api/grades/<int:grade_id>/characters', methods=['GET'])
def get_grade_characters(grade_id):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    grade = Grade.query.get_or_404(grade_id)
    
    query = db.session.query(Character).join(
        GradeCharacter, Character.id == GradeCharacter.character_id
    ).filter(
        GradeCharacter.grade_id == grade_id
    ).order_by(GradeCharacter.order_in_grade)
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    characters = []
    for char in pagination.items:
        characters.append({
            'id': char.id,
            'char': char.char,
            'pinyin': char.pinyin,
            'stroke_count': char.stroke_count,
            'strokes': [{
                'order': s.stroke_order,
                'name': s.stroke_name
            } for s in char.strokes]
        })
    
    return jsonify({
        'grade': {
            'id': grade.id,
            'name': grade.name,
            'description': grade.description
        },
        'characters': characters,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@bp.route('/api/characters/search', methods=['GET'])
def search_characters():
    query = request.args.get('q', '', type=str)
    if not query:
        return jsonify({'error': '请输入搜索关键词'}), 400
    
    characters = Character.query.filter(Character.char == query).first()
    if characters:
        return jsonify({
            'id': characters.id,
            'char': characters.char,
            'pinyin': characters.pinyin,
            'stroke_count': characters.stroke_count,
            'strokes': [{
                'order': s.stroke_order,
                'name': s.stroke_name
            } for s in characters.strokes]
        })
    else:
        return jsonify({'error': '未找到该汉字'}), 404

@bp.route('/api/characters/random', methods=['GET'])
def get_random_characters():
    count = request.args.get('count', 10, type=int)
    grade_id = request.args.get('grade_id', None, type=int)
    
    query = db.session.query(Character)
    if grade_id:
        query = query.join(
            GradeCharacter, Character.id == GradeCharacter.character_id
        ).filter(GradeCharacter.grade_id == grade_id)
    
    total = query.count()
    if total == 0:
        return jsonify({'characters': [], 'total': 0})
    
    count = min(count, total)
    
    all_chars = query.all()
    random_chars = random.sample(all_chars, count)
    
    characters = []
    for char in random_chars:
        characters.append({
            'id': char.id,
            'char': char.char,
            'pinyin': char.pinyin,
            'stroke_count': char.stroke_count,
            'strokes': [{
                'order': s.stroke_order,
                'name': s.stroke_name
            } for s in char.strokes]
        })
    
    return jsonify({
        'characters': characters,
        'total': total
    })

@bp.route('/api/characters/batch', methods=['POST'])
def get_batch_characters():
    data = request.get_json()
    chars = data.get('chars', [])
    
    if not chars:
        return jsonify({'error': '请提供汉字列表'}), 400
    
    result = []
    for char_text in chars:
        character = Character.query.filter(Character.char == char_text).first()
        if character:
            result.append({
                'id': character.id,
                'char': character.char,
                'pinyin': character.pinyin,
                'stroke_count': character.stroke_count,
                'strokes': [{
                    'order': s.stroke_order,
                    'name': s.stroke_name
                } for s in character.strokes]
            })
        else:
            result.append({
                'char': char_text,
                'found': False,
                'error': '未找到该汉字'
            })
    
    return jsonify({'characters': result})
