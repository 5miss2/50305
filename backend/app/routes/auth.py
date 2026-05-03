from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models import User
from app.models.user import UserRole, UserStatus

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    if user.status != UserStatus.ACTIVE:
        return jsonify({'error': '用户已被禁用，请联系管理员'}), 403
    
    access_token = create_access_token(identity=user.id, additional_claims={
        'username': user.username,
        'real_name': user.real_name,
        'role': user.role.value if user.role else None,
        'department_id': user.department_id
    })
    refresh_token = create_refresh_token(identity=user.id)
    
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    }), 200


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    user = User.query.get(identity)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    access_token = create_access_token(identity=user.id, additional_claims={
        'username': user.username,
        'real_name': user.real_name,
        'role': user.role.value if user.role else None,
        'department_id': user.department_id
    })
    
    return jsonify({
        'access_token': access_token
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    identity = get_jwt_identity()
    user = User.query.get(identity)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify(user.to_dict()), 200


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    identity = get_jwt_identity()
    user = User.query.get(identity)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if 'old_password' not in data or 'new_password' not in data:
        return jsonify({'error': '旧密码和新密码不能为空'}), 400
    
    if not user.check_password(data['old_password']):
        return jsonify({'error': '旧密码错误'}), 400
    
    if len(data['new_password']) < 6:
        return jsonify({'error': '新密码长度不能少于6位'}), 400
    
    user.password = data['new_password']
    db.session.commit()
    
    return jsonify({'message': '密码修改成功'}), 200
