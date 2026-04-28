from flask import Blueprint, jsonify, request, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Character, Grade, GradeCharacter, History
import random
import json

bp = Blueprint('practice', __name__)

OPERATION_TYPES = {
    'add': {'symbol': '+', 'name': '加法'},
    'subtract': {'symbol': '-', 'name': '减法'},
    'multiply': {'symbol': '×', 'name': '乘法'},
    'divide': {'symbol': '÷', 'name': '除法'}
}

def generate_math_question(operation, max_num=100, allow_negative=False):
    """生成数学练习题"""
    if operation == 'add':
        a = random.randint(1, max_num)
        b = random.randint(1, max_num)
        return {
            'num1': a,
            'num2': b,
            'operation': 'add',
            'symbol': '+',
            'answer': a + b
        }
    
    elif operation == 'subtract':
        a = random.randint(1, max_num)
        b = random.randint(1, max_num)
        if allow_negative:
            if random.choice([True, False]):
                a, b = b, a
        else:
            if a < b:
                a, b = b, a
        return {
            'num1': a,
            'num2': b,
            'operation': 'subtract',
            'symbol': '-',
            'answer': a - b
        }
    
    elif operation == 'multiply':
        a = random.randint(1, 9)
        b = random.randint(1, 9)
        return {
            'num1': a,
            'num2': b,
            'operation': 'multiply',
            'symbol': '×',
            'answer': a * b
        }
    
    elif operation == 'divide':
        b = random.randint(1, 9)
        answer = random.randint(1, 9)
        a = b * answer
        return {
            'num1': a,
            'num2': b,
            'operation': 'divide',
            'symbol': '÷',
            'answer': answer
        }
    
    return None

def add_history_record(user_id, action, characters, config):
    try:
        characters_json = json.dumps(characters, ensure_ascii=False)
        config_json = json.dumps(config, ensure_ascii=False) if config else None
        
        history = History(
            user_id=user_id,
            action=action,
            characters=characters_json,
            config=config_json
        )
        
        db.session.add(history)
        db.session.commit()
        return history
    except Exception as e:
        db.session.rollback()
        print(f"Error adding history: {e}")
        return None

@bp.route('/api/practice/generate', methods=['POST'])
@jwt_required(optional=True)
def generate_practice():
    data = request.get_json()
    
    mode = data.get('mode', 'grade')
    characters = []
    
    if mode == 'grade':
        grade_id = data.get('grade_id')
        if not grade_id:
            return jsonify({'error': '请选择年级'}), 400
        
        count = data.get('count', 20)
        
        query = db.session.query(Character).join(
            GradeCharacter, Character.id == GradeCharacter.character_id
        ).filter(GradeCharacter.grade_id == grade_id)
        
        all_chars = query.all()
        if len(all_chars) == 0:
            return jsonify({'error': '该年级暂无生字'}), 404
        
        if count > len(all_chars):
            count = len(all_chars)
        
        characters = random.sample(all_chars, count)
    
    elif mode == 'random':
        count = data.get('count', 20)
        grade_id = data.get('grade_id', None)
        
        query = db.session.query(Character)
        if grade_id:
            query = query.join(
                GradeCharacter, Character.id == GradeCharacter.character_id
            ).filter(GradeCharacter.grade_id == grade_id)
        
        all_chars = query.all()
        if len(all_chars) == 0:
            return jsonify({'error': '暂无可用生字'}), 404
        
        if count > len(all_chars):
            count = len(all_chars)
        
        characters = random.sample(all_chars, count)
    
    elif mode == 'custom':
        char_list = data.get('chars', [])
        if not char_list:
            return jsonify({'error': '请输入汉字'}), 400
        
        for char_text in char_list:
            character = Character.query.filter(Character.char == char_text).first()
            if character:
                characters.append(character)
            else:
                characters.append({'char': char_text, 'found': False})
    
    elif mode == 'math':
        operations = data.get('operations', ['add'])
        count = data.get('count', 20)
        max_num = data.get('max_num', 100)
        allow_negative = data.get('allow_negative', False)
        layout = data.get('layout', 'horizontal')
        
        if not operations or len(operations) == 0:
            return jsonify({'error': '请至少选择一种运算类型'}), 400
        
        if len(operations) > 2:
            return jsonify({'error': '最多只能选择两种运算类型混合'}), 400
        
        for op in operations:
            if op not in OPERATION_TYPES:
                return jsonify({'error': f'无效的运算类型: {op}'}), 400
        
        questions = []
        for _ in range(count):
            selected_op = random.choice(operations)
            question = generate_math_question(selected_op, max_num, allow_negative)
            if question:
                question['layout'] = layout
                questions.append(question)
        
        characters = questions
    
    else:
        return jsonify({'error': '无效的生成模式'}), 400
    
    if mode == 'math':
        config = {
            'mode': 'math',
            'operations': data.get('operations', ['add']),
            'count': data.get('count', 20),
            'max_num': data.get('max_num', 100),
            'allow_negative': data.get('allow_negative', False),
            'layout': data.get('layout', 'horizontal'),
            'char_size': data.get('char_size', 100),
            'spacing': data.get('spacing', 10),
            'show_answer': data.get('show_answer', False),
            'cols': data.get('cols', 3),
            'rows': data.get('rows', 8)
        }
    else:
        config = {
            'mode': 'chinese',
            'grid_type': data.get('grid_type', 'tian'),
            'char_size': data.get('char_size', 100),
            'spacing': data.get('spacing', 10),
            'is_outline': data.get('is_outline', False),
            'show_pinyin': data.get('show_pinyin', True),
            'show_stroke_order': data.get('show_stroke_order', False),
            'cols': data.get('cols', 8),
            'rows': data.get('rows', 10)
        }
    
    result = []
    if mode == 'math':
        result = characters
    else:
        for char in characters:
            if hasattr(char, 'id'):
                result.append({
                    'id': char.id,
                    'char': char.char,
                    'pinyin': char.pinyin,
                    'stroke_count': char.stroke_count,
                    'strokes': [{
                        'order': s.stroke_order,
                        'name': s.stroke_name
                    } for s in char.strokes] if hasattr(char, 'strokes') else [],
                    'found': True
                })
            else:
                result.append(char)
    
    user_id = get_jwt_identity()
    if user_id:
        history_chars = [{
            'id': c.get('id'),
            'char': c.get('char'),
            'pinyin': c.get('pinyin'),
            'found': c.get('found', True)
        } for c in result]
        
        add_history_record(user_id, 'practice', history_chars, config)
    
    return jsonify({
        'characters': result,
        'config': config,
        'total': len(result)
    })

@bp.route('/api/practice/preview', methods=['POST'])
def preview_practice():
    data = request.get_json()
    
    characters = data.get('characters', [])
    config = data.get('config', {})
    
    mode = config.get('mode', 'chinese')
    cols = config.get('cols', 8)
    rows = config.get('rows', 10)
    
    total_items = cols * rows
    display_items = characters[:total_items]
    
    while len(display_items) < total_items:
        display_items.append({})
    
    if mode == 'math':
        svg_content = generate_math_svg_preview(display_items, config, cols, rows)
    else:
        svg_content = generate_svg_preview(display_items, config, cols, rows)
    
    return jsonify({
        'svg': svg_content,
        'config': config
    })

def generate_svg_preview(characters, config, cols, rows):
    char_size = config.get('char_size', 100)
    spacing = config.get('spacing', 10)
    grid_type = config.get('grid_type', 'tian')
    is_outline = config.get('is_outline', False)
    show_pinyin = config.get('show_pinyin', True)
    
    cell_width = char_size + spacing
    cell_height = char_size + (spacing if not show_pinyin else spacing + 20)
    
    total_width = cell_width * cols
    total_height = cell_height * rows
    
    svg_parts = []
    svg_parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}" viewBox="0 0 {total_width} {total_height}">')
    svg_parts.append(f'<rect x="0" y="0" width="{total_width}" height="{total_height}" fill="white"/>')
    
    for row in range(rows):
        for col in range(cols):
            idx = row * cols + col
            if idx >= len(characters):
                continue
            
            char_data = characters[idx]
            char_text = char_data.get('char', '')
            pinyin = char_data.get('pinyin', '') if char_data.get('found', False) else ''
            
            x = col * cell_width + spacing / 2
            y = row * cell_height + (spacing / 2 if not show_pinyin else spacing / 2 + 20)
            
            draw_grid(svg_parts, x, y, char_size, grid_type)
            
            if char_text:
                fill_style = "none" if is_outline else "#333333"
                stroke_style = "#999999" if is_outline else "none"
                
                svg_parts.append(f'<text x="{x + char_size/2}" y="{y + char_size * 0.7}" '
                                f'font-family="KaiTi, STKaiti, SimKai, 楷体_GB2312, 楷体" '
                                f'font-size="{char_size * 0.85}" '
                                f'text-anchor="middle" '
                                f'fill="{fill_style}" '
                                f'stroke="{stroke_style}" '
                                f'stroke-width="1">{char_text}</text>')
            
            if show_pinyin and pinyin:
                svg_parts.append(f'<text x="{x + char_size/2}" y="{y - 5}" '
                                f'font-family="Arial, sans-serif" '
                                f'font-size="{char_size * 0.18}" '
                                f'text-anchor="middle" '
                                f'fill="#666666">{pinyin}</text>')
    
    svg_parts.append('</svg>')
    return ''.join(svg_parts)

def draw_grid(svg_parts, x, y, size, grid_type):
    grid_color = "#E8E8E8"
    center_color = "#D0D0D0"
    
    svg_parts.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" '
                    f'fill="none" stroke="{grid_color}" stroke-width="1"/>')
    
    if grid_type == 'tian' or grid_type == 'mi':
        svg_parts.append(f'<line x1="{x + size/2}" y1="{y}" x2="{x + size/2}" y2="{y + size}" '
                        f'stroke="{center_color}" stroke-width="0.8" stroke-dasharray="3,3"/>')
        svg_parts.append(f'<line x1="{x}" y1="{y + size/2}" x2="{x + size}" y2="{y + size/2}" '
                        f'stroke="{center_color}" stroke-width="0.8" stroke-dasharray="3,3"/>')
    
    if grid_type == 'mi':
        svg_parts.append(f'<line x1="{x}" y1="{y}" x2="{x + size}" y2="{y + size}" '
                        f'stroke="{center_color}" stroke-width="0.8" stroke-dasharray="3,3"/>')
        svg_parts.append(f'<line x1="{x + size}" y1="{y}" x2="{x}" y2="{y + size}" '
                        f'stroke="{center_color}" stroke-width="0.8" stroke-dasharray="3,3"/>')

def generate_math_svg_preview(questions, config, cols, rows):
    char_size = config.get('char_size', 100)
    spacing = config.get('spacing', 10)
    layout = config.get('layout', 'horizontal')
    show_answer = config.get('show_answer', False)
    
    if layout == 'vertical':
        cell_width = char_size * 2
        cell_height = char_size * 1.8
    else:
        cell_width = char_size * 2.5
        cell_height = char_size * 0.8
    
    total_width = cell_width * cols + spacing
    total_height = cell_height * rows + spacing
    
    svg_parts = []
    svg_parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}" viewBox="0 0 {total_width} {total_height}">')
    svg_parts.append(f'<rect x="0" y="0" width="{total_width}" height="{total_height}" fill="white"/>')
    
    for row in range(rows):
        for col in range(cols):
            idx = row * cols + col
            if idx >= len(questions):
                continue
            
            question = questions[idx]
            if not question or 'num1' not in question:
                continue
            
            x = col * cell_width + spacing
            y = row * cell_height + spacing
            
            if layout == 'vertical':
                draw_vertical_question(svg_parts, question, x, y, char_size, show_answer)
            else:
                draw_horizontal_question(svg_parts, question, x, y, char_size, show_answer)
    
    svg_parts.append('</svg>')
    return ''.join(svg_parts)

def draw_horizontal_question(svg_parts, question, x, y, size, show_answer):
    num1 = question.get('num1', 0)
    num2 = question.get('num2', 0)
    symbol = question.get('symbol', '+')
    answer = question.get('answer', 0)
    
    font_size = size * 0.35
    text_color = "#333333"
    
    svg_parts.append(f'<text x="{x}" y="{y + font_size}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">{num1}</text>')
    
    svg_parts.append(f'<text x="{x + font_size * 1.2}" y="{y + font_size}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">{symbol}</text>')
    
    svg_parts.append(f'<text x="{x + font_size * 2.2}" y="{y + font_size}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">{num2}</text>')
    
    svg_parts.append(f'<text x="{x + font_size * 3.2}" y="{y + font_size}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">=</text>')
    
    if show_answer:
        svg_parts.append(f'<text x="{x + font_size * 4.0}" y="{y + font_size}" '
                        f'font-family="Arial, sans-serif" '
                        f'font-size="{font_size}" '
                        f'fill="{text_color}">{answer}</text>')
    else:
        svg_parts.append(f'<line x1="{x + font_size * 3.8}" y1="{y + font_size - 2}" '
                        f'x2="{x + font_size * 5.2}" y2="{y + font_size - 2}" '
                        f'stroke="#999999" stroke-width="1.5"/>')

def draw_vertical_question(svg_parts, question, x, y, size, show_answer):
    num1 = question.get('num1', 0)
    num2 = question.get('num2', 0)
    symbol = question.get('symbol', '+')
    answer = question.get('answer', 0)
    
    font_size = size * 0.35
    text_color = "#333333"
    
    num1_str = str(num1)
    num2_str = str(num2)
    answer_str = str(answer)
    
    max_len = max(len(num1_str), len(num2_str), len(answer_str))
    
    symbol_offset = font_size * 0.8
    
    def get_x_pos(num_str, base_x):
        padding = (max_len - len(num_str)) * font_size * 0.7
        return base_x + symbol_offset + padding
    
    svg_parts.append(f'<text x="{get_x_pos(num1_str, x)}" y="{y + font_size}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">{num1_str}</text>')
    
    svg_parts.append(f'<text x="{x}" y="{y + font_size * 2.1}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">{symbol}</text>')
    
    svg_parts.append(f'<text x="{get_x_pos(num2_str, x)}" y="{y + font_size * 2.1}" '
                    f'font-family="Arial, sans-serif" '
                    f'font-size="{font_size}" '
                    f'fill="{text_color}">{num2_str}</text>')
    
    line_x_start = x - font_size * 0.3
    line_x_end = x + symbol_offset + max_len * font_size * 0.7 + font_size * 0.3
    svg_parts.append(f'<line x1="{line_x_start}" y1="{y + font_size * 2.5}" '
                    f'x2="{line_x_end}" y2="{y + font_size * 2.5}" '
                    f'stroke="#333333" stroke-width="1.5"/>')
    
    if show_answer:
        svg_parts.append(f'<text x="{get_x_pos(answer_str, x)}" y="{y + font_size * 3.6}" '
                        f'font-family="Arial, sans-serif" '
                        f'font-size="{font_size}" '
                        f'fill="{text_color}">{answer_str}</text>')
