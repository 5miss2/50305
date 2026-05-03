from datetime import datetime
from app import db, bcrypt
from enum import Enum


class UserRole(Enum):
    EMPLOYEE = 'employee'
    DEPT_MANAGER = 'dept_manager'
    HR = 'hr'
    ADMIN = 'admin'


class UserStatus(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    RESIGNED = 'resigned'


class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    employee_no = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    
    role = db.Column(db.Enum(UserRole), default=UserRole.EMPLOYEE, nullable=False)
    status = db.Column(db.Enum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    position_id = db.Column(db.Integer, db.ForeignKey('positions.id'))
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    join_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    department = db.relationship(
        'Department',
        foreign_keys=[department_id],
        back_populates='employees'
    )
    position = db.relationship('Position', back_populates='employees')
    manager = db.relationship('User', remote_side=[id], backref='subordinates')
    
    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'employee_no': self.employee_no,
            'email': self.email,
            'phone': self.phone,
            'role': self.role.value if self.role else None,
            'status': self.status.value if self.status else None,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'position_id': self.position_id,
            'position_name': self.position.name if self.position else None,
            'manager_id': self.manager_id,
            'manager_name': self.manager.real_name if self.manager else None,
            'join_date': self.join_date.isoformat() if self.join_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
