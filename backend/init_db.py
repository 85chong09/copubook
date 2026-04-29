import json
import os
from datetime import datetime
from flask import Flask
from config import Config
from models import db, Character, Stroke, Grade, GradeCharacter

def load_json_file(filename):
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    filepath = os.path.join(data_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def init_database():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        print("正在初始化数据库...")
        
        grades_data = load_json_file('grades_data.json')
        stroke_data = load_json_file('stroke_data.json')
        pinyin_data = load_json_file('pinyin_data.json')
        
        grade1_chars = load_json_file('grade1_chars.json')
        grade2_chars = load_json_file('grade2_chars.json')
        grade3_chars = load_json_file('grade3_chars.json')
        
        grade_char_mapping = {
            1: grade1_chars,
            2: grade1_chars,
            3: grade2_chars,
            4: grade2_chars,
            5: grade3_chars,
            6: grade3_chars
        }
        
        print("正在添加年级数据...")
        for grade_info in grades_data:
            grade = Grade(
                id=grade_info['id'],
                name=grade_info['name'],
                description=grade_info['description']
            )
            db.session.add(grade)
        
        db.session.commit()
        
        print("正在添加汉字数据...")
        all_chars = set()
        for grade_id, chars in grade_char_mapping.items():
            for char in chars:
                if char:
                    all_chars.add(char)
        
        char_dict = {}
        for char_text in all_chars:
            if not char_text:
                continue
                
            strokes = stroke_data.get(char_text, [])
            pinyin = pinyin_data.get(char_text, '')
            
            character = Character(
                char=char_text,
                pinyin=pinyin,
                stroke_count=len(strokes)
            )
            db.session.add(character)
            db.session.flush()
            
            char_dict[char_text] = character.id
            
            for idx, stroke_name in enumerate(strokes):
                stroke = Stroke(
                    character_id=character.id,
                    stroke_order=idx + 1,
                    stroke_name=stroke_name
                )
                db.session.add(stroke)
        
        db.session.commit()
        print(f"已添加 {len(char_dict)} 个汉字")
        
        print("正在添加年级汉字关联...")
        for grade_id, chars in grade_char_mapping.items():
            order = 1
            added_chars = set()
            for char_text in chars:
                if char_text and char_text in char_dict and char_text not in added_chars:
                    grade_char = GradeCharacter(
                        grade_id=grade_id,
                        character_id=char_dict[char_text],
                        order_in_grade=order
                    )
                    db.session.add(grade_char)
                    added_chars.add(char_text)
                    order += 1
        
        db.session.commit()
        
        print("数据库初始化完成！")
        print(f"\n统计信息：")
        print(f"- 年级数: {Grade.query.count()}")
        print(f"- 汉字数: {Character.query.count()}")
        print(f"- 笔画数: {Stroke.query.count()}")
        print(f"- 年级汉字关联数: {GradeCharacter.query.count()}")

if __name__ == '__main__':
    init_database()
