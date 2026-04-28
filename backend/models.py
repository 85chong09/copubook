from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Character(db.Model):
    __tablename__ = 'characters'
    
    id = db.Column(db.Integer, primary_key=True)
    char = db.Column(db.String(1), unique=True, nullable=False)
    pinyin = db.Column(db.String(50), default='')
    stroke_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    strokes = db.relationship('Stroke', backref='character', lazy=True, cascade='all, delete-orphan')
    grade_relations = db.relationship('GradeCharacter', backref='character', lazy=True)

class Stroke(db.Model):
    __tablename__ = 'strokes'
    
    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    stroke_order = db.Column(db.Integer, nullable=False)
    stroke_name = db.Column(db.String(20), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('character_id', 'stroke_order'), )

class Grade(db.Model):
    __tablename__ = 'grades'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False)
    description = db.Column(db.String(100), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    character_relations = db.relationship('GradeCharacter', backref='grade', lazy=True)

class GradeCharacter(db.Model):
    __tablename__ = 'grade_characters'
    
    id = db.Column(db.Integer, primary_key=True)
    grade_id = db.Column(db.Integer, db.ForeignKey('grades.id'), nullable=False)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    order_in_grade = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('grade_id', 'character_id'), )
