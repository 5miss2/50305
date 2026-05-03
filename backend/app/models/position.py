from datetime import datetime
from app import db


class Position(db.Model):
    __tablename__ = 'positions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    description = db.Column(db.Text)
    
    level = db.Column(db.Integer, default=1)
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    department = db.relationship('Department', backref='positions')
    employees = db.relationship('User', back_populates='position')
    kpi_rules = db.relationship('KpiRule', back_populates='position', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'level': self.level,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'employee_count': len(self.employees) if self.employees else 0,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
