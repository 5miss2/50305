from datetime import datetime
from app import db
from enum import Enum


class KpiRuleStatus(Enum):
    DRAFT = 'draft'
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class KpiRule(db.Model):
    __tablename__ = 'kpi_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    position_id = db.Column(db.Integer, db.ForeignKey('positions.id'), nullable=False)
    indicator_id = db.Column(db.Integer, db.ForeignKey('indicators.id'), nullable=False)
    
    weight = db.Column(db.Float, default=1.0, nullable=False)
    target_value = db.Column(db.Float)
    minimum_value = db.Column(db.Float)
    excellent_value = db.Column(db.Float)
    
    score_criteria = db.Column(db.JSON)
    evaluation_method = db.Column(db.Text)
    
    is_mandatory = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)
    
    status = db.Column(db.Enum(KpiRuleStatus), default=KpiRuleStatus.DRAFT, nullable=False)
    
    effective_date = db.Column(db.Date)
    expire_date = db.Column(db.Date)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    position = db.relationship('Position', back_populates='kpi_rules')
    indicator = db.relationship('Indicator', back_populates='kpi_rules')
    creator = db.relationship('User', backref='created_kpi_rules')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'position_id': self.position_id,
            'position_name': self.position.name if self.position else None,
            'indicator_id': self.indicator_id,
            'indicator_name': self.indicator.name if self.indicator else None,
            'indicator_type': self.indicator.type.value if self.indicator and self.indicator.type else None,
            'weight': self.weight,
            'target_value': self.target_value,
            'minimum_value': self.minimum_value,
            'excellent_value': self.excellent_value,
            'score_criteria': self.score_criteria,
            'evaluation_method': self.evaluation_method,
            'is_mandatory': self.is_mandatory,
            'sort_order': self.sort_order,
            'status': self.status.value if self.status else None,
            'effective_date': self.effective_date.isoformat() if self.effective_date else None,
            'expire_date': self.expire_date.isoformat() if self.expire_date else None,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
