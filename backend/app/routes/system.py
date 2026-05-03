from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Department, Position
from app.models.user import UserRole, UserStatus
from functools import wraps

system_bp = Blueprint('system', __name__)


def admin_required(f):
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        identity = get_jwt_identity()
        user = User.query.get(identity)
        
        if not user or user.role not in [UserRole.ADMIN, UserRole.HR]:
            return jsonify({'error': '权限不足'}), 403
        
        return f(*args, **kwargs)
    return decorated_function


@system_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    keyword = request.args.get('keyword', '')
    department_id = request.args.get('department_id', None, type=int)
    role = request.args.get('role', None)
    status = request.args.get('status', None)
    
    query = User.query
    
    if keyword:
        query = query.filter(
            (User.username.contains(keyword)) |
            (User.real_name.contains(keyword)) |
            (User.employee_no.contains(keyword))
        )
    
    if department_id:
        query = query.filter(User.department_id == department_id)
    
    if role:
        query = query.filter(User.role == UserRole(role))
    
    if status:
        query = query.filter(User.status == UserStatus(status))
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [user.to_dict() for user in pagination.items]
    }), 200


@system_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify(user.to_dict()), 200


@system_bp.route('/users', methods=['POST'])
@admin_required
def create_user():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['username', 'real_name', 'employee_no']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(employee_no=data['employee_no']).first():
        return jsonify({'error': '员工编号已存在'}), 400
    
    user = User(
        username=data['username'],
        real_name=data['real_name'],
        employee_no=data['employee_no'],
        email=data.get('email'),
        phone=data.get('phone'),
        role=UserRole(data['role']) if data.get('role') else UserRole.EMPLOYEE,
        status=UserStatus(data['status']) if data.get('status') else UserStatus.ACTIVE,
        department_id=data.get('department_id'),
        position_id=data.get('position_id'),
        manager_id=data.get('manager_id'),
        created_by=identity
    )
    
    user.password = data.get('password', '123456')
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user.to_dict()), 201


@system_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if 'username' in data and data['username'] != user.username:
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400
        user.username = data['username']
    
    if 'employee_no' in data and data['employee_no'] != user.employee_no:
        if User.query.filter_by(employee_no=data['employee_no']).first():
            return jsonify({'error': '员工编号已存在'}), 400
        user.employee_no = data['employee_no']
    
    if 'real_name' in data:
        user.real_name = data['real_name']
    if 'email' in data:
        user.email = data['email']
    if 'phone' in data:
        user.phone = data['phone']
    if 'role' in data:
        user.role = UserRole(data['role'])
    if 'status' in data:
        user.status = UserStatus(data['status'])
    if 'department_id' in data:
        user.department_id = data['department_id']
    if 'position_id' in data:
        user.position_id = data['position_id']
    if 'manager_id' in data:
        user.manager_id = data['manager_id']
    if 'password' in data and data['password']:
        user.password = data['password']
    
    db.session.commit()
    
    return jsonify(user.to_dict()), 200


@system_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@system_bp.route('/departments', methods=['GET'])
@jwt_required()
def get_departments():
    parent_id = request.args.get('parent_id', None, type=int)
    include_children = request.args.get('include_children', 'false').lower() == 'true'
    
    query = Department.query
    
    if parent_id is not None:
        query = query.filter(Department.parent_id == parent_id)
    else:
        query = query.filter(Department.parent_id == None)
    
    departments = query.order_by(Department.sort_order, Department.id).all()
    
    return jsonify([dept.to_dict(include_children=include_children) for dept in departments]), 200


@system_bp.route('/departments/<int:dept_id>', methods=['GET'])
@jwt_required()
def get_department(dept_id):
    dept = Department.query.get(dept_id)
    
    if not dept:
        return jsonify({'error': '部门不存在'}), 404
    
    return jsonify(dept.to_dict(include_children=True)), 200


@system_bp.route('/departments', methods=['POST'])
@admin_required
def create_department():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'code']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    if Department.query.filter_by(code=data['code']).first():
        return jsonify({'error': '部门编码已存在'}), 400
    
    dept = Department(
        name=data['name'],
        code=data['code'],
        description=data.get('description'),
        parent_id=data.get('parent_id'),
        manager_id=data.get('manager_id'),
        sort_order=data.get('sort_order', 0),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(dept)
    db.session.commit()
    
    return jsonify(dept.to_dict()), 201


@system_bp.route('/departments/<int:dept_id>', methods=['PUT'])
@admin_required
def update_department(dept_id):
    dept = Department.query.get(dept_id)
    
    if not dept:
        return jsonify({'error': '部门不存在'}), 404
    
    data = request.get_json()
    
    if 'code' in data and data['code'] != dept.code:
        if Department.query.filter_by(code=data['code']).first():
            return jsonify({'error': '部门编码已存在'}), 400
        dept.code = data['code']
    
    if 'name' in data:
        dept.name = data['name']
    if 'description' in data:
        dept.description = data['description']
    if 'parent_id' in data:
        if dept_id == data['parent_id']:
            return jsonify({'error': '不能将自己设为上级部门'}), 400
        dept.parent_id = data['parent_id']
    if 'manager_id' in data:
        dept.manager_id = data['manager_id']
    if 'sort_order' in data:
        dept.sort_order = data['sort_order']
    if 'is_active' in data:
        dept.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify(dept.to_dict()), 200


@system_bp.route('/departments/<int:dept_id>', methods=['DELETE'])
@admin_required
def delete_department(dept_id):
    dept = Department.query.get(dept_id)
    
    if not dept:
        return jsonify({'error': '部门不存在'}), 404
    
    if dept.children:
        return jsonify({'error': '请先删除子部门'}), 400
    
    if dept.employees:
        return jsonify({'error': '部门下还有员工，请先调整员工部门'}), 400
    
    db.session.delete(dept)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@system_bp.route('/positions', methods=['GET'])
@jwt_required()
def get_positions():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    department_id = request.args.get('department_id', None, type=int)
    keyword = request.args.get('keyword', '')
    
    query = Position.query
    
    if keyword:
        query = query.filter(
            (Position.name.contains(keyword)) |
            (Position.code.contains(keyword))
        )
    
    if department_id:
        query = query.filter(Position.department_id == department_id)
    
    pagination = query.order_by(Position.level, Position.sort_order).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [pos.to_dict() for pos in pagination.items]
    }), 200


@system_bp.route('/positions/<int:pos_id>', methods=['GET'])
@jwt_required()
def get_position(pos_id):
    pos = Position.query.get(pos_id)
    
    if not pos:
        return jsonify({'error': '岗位不存在'}), 404
    
    return jsonify(pos.to_dict()), 200


@system_bp.route('/positions', methods=['POST'])
@admin_required
def create_position():
    data = request.get_json()
    
    required_fields = ['name', 'code']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    if Position.query.filter_by(code=data['code']).first():
        return jsonify({'error': '岗位编码已存在'}), 400
    
    pos = Position(
        name=data['name'],
        code=data['code'],
        description=data.get('description'),
        level=data.get('level', 1),
        sort_order=data.get('sort_order', 0),
        is_active=data.get('is_active', True),
        department_id=data.get('department_id')
    )
    
    db.session.add(pos)
    db.session.commit()
    
    return jsonify(pos.to_dict()), 201


@system_bp.route('/positions/<int:pos_id>', methods=['PUT'])
@admin_required
def update_position(pos_id):
    pos = Position.query.get(pos_id)
    
    if not pos:
        return jsonify({'error': '岗位不存在'}), 404
    
    data = request.get_json()
    
    if 'code' in data and data['code'] != pos.code:
        if Position.query.filter_by(code=data['code']).first():
            return jsonify({'error': '岗位编码已存在'}), 400
        pos.code = data['code']
    
    if 'name' in data:
        pos.name = data['name']
    if 'description' in data:
        pos.description = data['description']
    if 'level' in data:
        pos.level = data['level']
    if 'sort_order' in data:
        pos.sort_order = data['sort_order']
    if 'is_active' in data:
        pos.is_active = data['is_active']
    if 'department_id' in data:
        pos.department_id = data['department_id']
    
    db.session.commit()
    
    return jsonify(pos.to_dict()), 200


@system_bp.route('/positions/<int:pos_id>', methods=['DELETE'])
@admin_required
def delete_position(pos_id):
    pos = Position.query.get(pos_id)
    
    if not pos:
        return jsonify({'error': '岗位不存在'}), 404
    
    if pos.employees:
        return jsonify({'error': '岗位下还有员工，请先调整员工岗位'}), 400
    
    db.session.delete(pos)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200
