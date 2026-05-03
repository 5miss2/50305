from datetime import datetime, date
from app import db
from enum import Enum


class BonusType(Enum):
    PERFORMANCE_BONUS = 'performance_bonus'
    YEAR_END_BONUS = 'year_end_bonus'
    SPECIAL_BONUS = 'special_bonus'


class CalculationMethod(Enum):
    FIXED_AMOUNT = 'fixed_amount'
    PERCENTAGE_OF_SALARY = 'percentage_of_salary'
    SCORE_BASED = 'score_based'
    LEVEL_BASED = 'level_based'


class SalaryRule(db.Model):
    __tablename__ = 'salary_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    bonus_type = db.Column(db.Enum(BonusType), default=BonusType.PERFORMANCE_BONUS, nullable=False)
    calculation_method = db.Column(db.Enum(CalculationMethod), default=CalculationMethod.LEVEL_BASED, nullable=False)
    
    position_id = db.Column(db.Integer, db.ForeignKey('positions.id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    performance_level_id = db.Column(db.Integer, db.ForeignKey('performance_levels.id'))
    
    fixed_amount = db.Column(db.Float)
    salary_percentage = db.Column(db.Float)
    score_multiplier = db.Column(db.Float)
    
    level_based_config = db.Column(db.JSON)
    
    effective_date = db.Column(db.Date)
    expire_date = db.Column(db.Date)
    
    is_active = db.Column(db.Boolean, default=True)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    position = db.relationship('Position', backref='salary_rules')
    department = db.relationship('Department', backref='salary_rules')
    performance_level = db.relationship('PerformanceLevel', backref='salary_rules')
    creator = db.relationship('User', backref='created_salary_rules')
    calculations = db.relationship('SalaryCalculation', back_populates='salary_rule', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'bonus_type': self.bonus_type.value if self.bonus_type else None,
            'calculation_method': self.calculation_method.value if self.calculation_method else None,
            'position_id': self.position_id,
            'position_name': self.position.name if self.position else None,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'performance_level_id': self.performance_level_id,
            'performance_level_name': self.performance_level.name if self.performance_level else None,
            'fixed_amount': self.fixed_amount,
            'salary_percentage': self.salary_percentage,
            'score_multiplier': self.score_multiplier,
            'level_based_config': self.level_based_config,
            'effective_date': self.effective_date.isoformat() if self.effective_date else None,
            'expire_date': self.expire_date.isoformat() if self.expire_date else None,
            'is_active': self.is_active,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class SalaryCalculation(db.Model):
    __tablename__ = 'salary_calculations'
    
    id = db.Column(db.Integer, primary_key=True)
    salary_rule_id = db.Column(db.Integer, db.ForeignKey('salary_rules.id'), nullable=False)
    evaluation_result_id = db.Column(db.Integer, db.ForeignKey('evaluation_results.id'))
    
    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    base_salary = db.Column(db.Float)
    performance_score = db.Column(db.Float)
    performance_level = db.Column(db.String(20))
    
    calculated_amount = db.Column(db.Float, nullable=False)
    calculation_details = db.Column(db.JSON)
    
    period_start = db.Column(db.Date)
    period_end = db.Column(db.Date)
    
    is_paid = db.Column(db.Boolean, default=False)
    paid_at = db.Column(db.DateTime)
    paid_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    remark = db.Column(db.Text)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    salary_rule = db.relationship('SalaryRule', back_populates='calculations')
    evaluation_result = db.relationship('EvaluationResult', backref='salary_calculations')
    employee = db.relationship('User', foreign_keys=[employee_id], backref='salary_calculations')
    payer = db.relationship('User', foreign_keys=[paid_by], backref='paid_salaries')
    creator = db.relationship('User', foreign_keys=[created_by], backref='created_calculations')
    
    def to_dict(self):
        return {
            'id': self.id,
            'salary_rule_id': self.salary_rule_id,
            'salary_rule_name': self.salary_rule.name if self.salary_rule else None,
            'evaluation_result_id': self.evaluation_result_id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.real_name if self.employee else None,
            'employee_no': self.employee.employee_no if self.employee else None,
            'base_salary': self.base_salary,
            'performance_score': self.performance_score,
            'performance_level': self.performance_level,
            'calculated_amount': self.calculated_amount,
            'calculation_details': self.calculation_details,
            'period_start': self.period_start.isoformat() if self.period_start else None,
            'period_end': self.period_end.isoformat() if self.period_end else None,
            'is_paid': self.is_paid,
            'paid_at': self.paid_at.isoformat() if self.paid_at else None,
            'paid_by': self.paid_by,
            'payer_name': self.payer.real_name if self.payer else None,
            'remark': self.remark,
            'created_by': self.created_by,
            'creator_name': self.creator.real_name if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
