from datetime import datetime
from app import db
from enum import Enum


class LevelType(Enum):
    EXCELLENT = 'excellent'
    GOOD = 'good'
    QUALIFIED = 'qualified'
    NEEDS_IMPROVEMENT = 'needs_improvement'
    UNSATISFACTORY = 'unsatisfactory'


class PerformanceLevel(db.Model):
    __tablename__ = 'performance_levels'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    
    type = db.Column(db.Enum(LevelType), nullable=False)
    description = db.Column(db.Text)
    
    score_min = db.Column(db.Float, nullable=False)
    score_max = db.Column(db.Float, nullable=False)
    
    color = db.Column(db.String(20), default='#000000')
    sort_order = db.Column(db.Integer, default=0)
    
    is_active = db.Column(db.Boolean, default=True)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref='created_performance_levels')
    distributions = db.relationship('LevelDistribution', back_populates='performance_level', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'type': self.type.value if self.type else None,
            'description': self.description,
            'score_min': self.score_min,
            'score_max': self.score_max,
            'color': self.color,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class LevelDistribution(db.Model):
    __tablename__ = 'level_distributions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    evaluation_id = db.Column(db.Integer, db.ForeignKey('evaluations.id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    performance_level_id = db.Column(db.Integer, db.ForeignKey('performance_levels.id'), nullable=False)
    
    min_percentage = db.Column(db.Float, default=0)
    max_percentage = db.Column(db.Float, default=100)
    target_percentage = db.Column(db.Float)
    
    min_count = db.Column(db.Integer)
    max_count = db.Column(db.Integer)
    
    actual_count = db.Column(db.Integer, default=0)
    actual_percentage = db.Column(db.Float, default=0)
    
    is_mandatory = db.Column(db.Boolean, default=False)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    evaluation = db.relationship('Evaluation', backref='level_distributions')
    department = db.relationship('Department', backref='level_distributions')
    performance_level = db.relationship('PerformanceLevel', back_populates='distributions')
    creator = db.relationship('User', backref='created_distributions')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'evaluation_id': self.evaluation_id,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'performance_level_id': self.performance_level_id,
            'performance_level_name': self.performance_level.name if self.performance_level else None,
            'performance_level_code': self.performance_level.code if self.performance_level else None,
            'performance_level_type': self.performance_level.type.value if self.performance_level and self.performance_level.type else None,
            'min_percentage': self.min_percentage,
            'max_percentage': self.max_percentage,
            'target_percentage': self.target_percentage,
            'min_count': self.min_count,
            'max_count': self.max_count,
            'actual_count': self.actual_count,
            'actual_percentage': self.actual_percentage,
            'is_mandatory': self.is_mandatory,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
