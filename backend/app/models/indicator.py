from datetime import datetime
from app import db
from enum import Enum


class IndicatorType(Enum):
    QUANTITATIVE = 'quantitative'
    QUALITATIVE = 'qualitative'


class IndicatorCategory(Enum):
    FINANCIAL = 'financial'
    CUSTOMER = 'customer'
    INTERNAL_PROCESS = 'internal_process'
    LEARNING_GROWTH = 'learning_growth'
    OTHER = 'other'


class IndicatorStatus(Enum):
    DRAFT = 'draft'
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class Indicator(db.Model):
    __tablename__ = 'indicators'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    
    type = db.Column(db.Enum(IndicatorType), default=IndicatorType.QUANTITATIVE, nullable=False)
    category = db.Column(db.Enum(IndicatorCategory), default=IndicatorCategory.OTHER, nullable=False)
    
    unit = db.Column(db.String(50))
    target_value = db.Column(db.Float)
    threshold_value = db.Column(db.Float)
    
    calculation_method = db.Column(db.Text)
    evaluation_standard = db.Column(db.Text)
    score_range_min = db.Column(db.Float, default=0)
    score_range_max = db.Column(db.Float, default=100)
    
    is_core = db.Column(db.Boolean, default=False)
    weight = db.Column(db.Float, default=1.0)
    
    status = db.Column(db.Enum(IndicatorStatus), default=IndicatorStatus.DRAFT, nullable=False)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref='created_indicators')
    kpi_rules = db.relationship('KpiRule', back_populates='indicator')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'type': self.type.value if self.type else None,
            'category': self.category.value if self.category else None,
            'unit': self.unit,
            'target_value': self.target_value,
            'threshold_value': self.threshold_value,
            'calculation_method': self.calculation_method,
            'evaluation_standard': self.evaluation_standard,
            'score_range_min': self.score_range_min,
            'score_range_max': self.score_range_max,
            'is_core': self.is_core,
            'weight': self.weight,
            'status': self.status.value if self.status else None,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
