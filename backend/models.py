from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Challenge(db.Model):
    __tablename__ = 'challenges'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    short_description = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(10), nullable=False)  # 'bajo', 'medio', 'alto'
    state = db.Column(db.String(20), nullable=False, default='pendiente')  # 'pendiente','en proceso','completado'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'short_description': self.short_description,
            'category': self.category,
            'difficulty': self.difficulty,
            'state': self.state,
            'created_at': self.created_at.isoformat()
        }
