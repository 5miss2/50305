from datetime import datetime, date
from app import db
from enum import Enum


class EvaluationPeriodType(Enum):
    MONTHLY = 'monthly'
    QUARTERLY = 'quarterly'
    HALF_YEARLY = 'half_yearly'
    YEARLY = 'yearly'
    CUSTOM = 'custom'


class EvaluationStatus(Enum):
    DRAFT = 'draft'
    PUBLISHED = 'published'
    SELF_EVALUATING = 'self_evaluating'
    PEER_EVALUATING = 'peer_evaluating'
    MANAGER_EVALUATING = 'manager_evaluating'
    CALIBRATING = 'calibrating'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'


class EvaluationType(Enum):
    REGULAR = 'regular'
    PROMOTION = 'promotion'
    PROBATION = 'probation'
    ANNUAL = 'annual'


class EvaluationTemplate(db.Model):
    __tablename__ = 'evaluation_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    period_type = db.Column(db.Enum(EvaluationPeriodType), nullable=False)
    type = db.Column(db.Enum(EvaluationType), default=EvaluationType.REGULAR, nullable=False)
    
    position_id = db.Column(db.Integer, db.ForeignKey('positions.id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    
    is_active = db.Column(db.Boolean, default=True)
    is_default = db.Column(db.Boolean, default=False)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    evaluation_items = db.relationship('EvaluationItem', back_populates='template', cascade='all, delete-orphan')
    position = db.relationship('Position', backref='evaluation_templates')
    department = db.relationship('Department', backref='evaluation_templates')
    creator = db.relationship('User', backref='created_templates')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'period_type': self.period_type.value if self.period_type else None,
            'type': self.type.value if self.type else None,
            'position_id': self.position_id,
            'position_name': self.position.name if self.position else None,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'is_active': self.is_active,
            'is_default': self.is_default,
            'item_count': len(self.evaluation_items) if self.evaluation_items else 0,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class EvaluationItem(db.Model):
    __tablename__ = 'evaluation_items'
    
    id = db.Column(db.Integer, primary_key=True)
    template_id = db.Column(db.Integer, db.ForeignKey('evaluation_templates.id'), nullable=False)
    indicator_id = db.Column(db.Integer, db.ForeignKey('indicators.id'))
    
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    weight = db.Column(db.Float, default=1.0, nullable=False)
    score_range_min = db.Column(db.Float, default=0)
    score_range_max = db.Column(db.Float, default=100)
    
    evaluation_method = db.Column(db.Text)
    score_criteria = db.Column(db.JSON)
    
    sort_order = db.Column(db.Integer, default=0)
    is_mandatory = db.Column(db.Boolean, default=True)
    
    template = db.relationship('EvaluationTemplate', back_populates='evaluation_items')
    indicator = db.relationship('Indicator', backref='evaluation_items')
    
    def to_dict(self):
        return {
            'id': self.id,
            'template_id': self.template_id,
            'indicator_id': self.indicator_id,
            'indicator_name': self.indicator.name if self.indicator else None,
            'name': self.name,
            'description': self.description,
            'weight': self.weight,
            'score_range_min': self.score_range_min,
            'score_range_max': self.score_range_max,
            'evaluation_method': self.evaluation_method,
            'score_criteria': self.score_criteria,
            'sort_order': self.sort_order,
            'is_mandatory': self.is_mandatory
        }


class Evaluation(db.Model):
    __tablename__ = 'evaluations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    template_id = db.Column(db.Integer, db.ForeignKey('evaluation_templates.id'))
    period_type = db.Column(db.Enum(EvaluationPeriodType), nullable=False)
    type = db.Column(db.Enum(EvaluationType), default=EvaluationType.REGULAR, nullable=False)
    
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    
    self_eval_start = db.Column(db.DateTime)
    self_eval_end = db.Column(db.DateTime)
    peer_eval_start = db.Column(db.DateTime)
    peer_eval_end = db.Column(db.DateTime)
    manager_eval_start = db.Column(db.DateTime)
    manager_eval_end = db.Column(db.DateTime)
    
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    target_department_ids = db.Column(db.JSON)
    target_position_ids = db.Column(db.JSON)
    target_employee_ids = db.Column(db.JSON)
    
    status = db.Column(db.Enum(EvaluationStatus), default=EvaluationStatus.DRAFT, nullable=False)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    template = db.relationship('EvaluationTemplate', backref='evaluations')
    department = db.relationship('Department', backref='evaluations')
    creator = db.relationship('User', backref='created_evaluations')
    evaluation_results = db.relationship('EvaluationResult', back_populates='evaluation', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'template_id': self.template_id,
            'template_name': self.template.name if self.template else None,
            'period_type': self.period_type.value if self.period_type else None,
            'type': self.type.value if self.type else None,
            'period_start': self.period_start.isoformat() if self.period_start else None,
            'period_end': self.period_end.isoformat() if self.period_end else None,
            'self_eval_start': self.self_eval_start.isoformat() if self.self_eval_start else None,
            'self_eval_end': self.self_eval_end.isoformat() if self.self_eval_end else None,
            'peer_eval_start': self.peer_eval_start.isoformat() if self.peer_eval_start else None,
            'peer_eval_end': self.peer_eval_end.isoformat() if self.peer_eval_end else None,
            'manager_eval_start': self.manager_eval_start.isoformat() if self.manager_eval_start else None,
            'manager_eval_end': self.manager_eval_end.isoformat() if self.manager_eval_end else None,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'target_department_ids': self.target_department_ids,
            'target_position_ids': self.target_position_ids,
            'target_employee_ids': self.target_employee_ids,
            'status': self.status.value if self.status else None,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class EvaluationResult(db.Model):
    __tablename__ = 'evaluation_results'
    
    id = db.Column(db.Integer, primary_key=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey('evaluations.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    self_evaluation_score = db.Column(db.Float)
    self_evaluation_remark = db.Column(db.Text)
    self_evaluated_at = db.Column(db.DateTime)
    
    peer_evaluation_score = db.Column(db.Float)
    peer_evaluated_at = db.Column(db.DateTime)
    
    manager_evaluation_score = db.Column(db.Float)
    manager_evaluation_remark = db.Column(db.Text)
    manager_evaluated_at = db.Column(db.DateTime)
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    final_score = db.Column(db.Float)
    final_level = db.Column(db.String(20))
    final_remark = db.Column(db.Text)
    
    calibration_score = db.Column(db.Float)
    calibration_remark = db.Column(db.Text)
    calibrated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    calibrated_at = db.Column(db.DateTime)
    
    item_scores = db.Column(db.JSON)
    
    salary_bonus_amount = db.Column(db.Float)
    salary_bonus_calculated = db.Column(db.Boolean, default=False)
    
    is_submitted = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    evaluation = db.relationship('Evaluation', back_populates='evaluation_results')
    employee = db.relationship('User', foreign_keys=[employee_id], backref='my_evaluations')
    manager = db.relationship('User', foreign_keys=[manager_id], backref='managed_evaluations')
    calibrator = db.relationship('User', foreign_keys=[calibrated_by], backref='calibrated_evaluations')
    
    def to_dict(self):
        return {
            'id': self.id,
            'evaluation_id': self.evaluation_id,
            'evaluation_name': self.evaluation.name if self.evaluation else None,
            'employee_id': self.employee_id,
            'employee_name': self.employee.real_name if self.employee else None,
            'employee_no': self.employee.employee_no if self.employee else None,
            'department_id': self.employee.department_id if self.employee else None,
            'department_name': self.employee.department.name if self.employee and self.employee.department else None,
            'self_evaluation_score': self.self_evaluation_score,
            'self_evaluation_remark': self.self_evaluation_remark,
            'self_evaluated_at': self.self_evaluated_at.isoformat() if self.self_evaluated_at else None,
            'peer_evaluation_score': self.peer_evaluation_score,
            'peer_evaluated_at': self.peer_evaluated_at.isoformat() if self.peer_evaluated_at else None,
            'manager_evaluation_score': self.manager_evaluation_score,
            'manager_evaluation_remark': self.manager_evaluation_remark,
            'manager_evaluated_at': self.manager_evaluated_at.isoformat() if self.manager_evaluated_at else None,
            'manager_id': self.manager_id,
            'manager_name': self.manager.real_name if self.manager else None,
            'final_score': self.final_score,
            'final_level': self.final_level,
            'final_remark': self.final_remark,
            'calibration_score': self.calibration_score,
            'calibration_remark': self.calibration_remark,
            'calibrated_by': self.calibrated_by,
            'calibrator_name': self.calibrator.real_name if self.calibrator else None,
            'calibrated_at': self.calibrated_at.isoformat() if self.calibrated_at else None,
            'item_scores': self.item_scores,
            'salary_bonus_amount': self.salary_bonus_amount,
            'salary_bonus_calculated': self.salary_bonus_calculated,
            'is_submitted': self.is_submitted,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
