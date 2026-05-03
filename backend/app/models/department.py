from datetime import datetime
from app import db


class Department(db.Model):
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    description = db.Column(db.Text)
    
    parent_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = db.relationship('Department', remote_side=[id], backref='children')
    manager = db.relationship(
        'User',
        foreign_keys=[manager_id],
        backref='managed_departments'
    )
    employees = db.relationship(
        'User',
        foreign_keys='User.department_id',
        back_populates='department'
    )
    
    def to_dict(self, include_children=False):
        result = {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'parent_id': self.parent_id,
            'parent_name': self.parent.name if self.parent else None,
            'manager_id': self.manager_id,
            'manager_name': self.manager.real_name if self.manager else None,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'employee_count': len(self.employees) if self.employees else 0,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        if include_children and self.children:
            result['children'] = [child.to_dict(include_children=True) for child in self.children]
        return result
