from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, KpiRule, Position, Indicator
from app.models.kpi_rule import KpiRuleStatus
from app.routes.system import admin_required

kpi_bp = Blueprint('kpi', __name__)


@kpi_bp.route('/rules', methods=['GET'])
@jwt_required()
def get_kpi_rules():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    position_id = request.args.get('position_id', None, type=int)
    indicator_id = request.args.get('indicator_id', None, type=int)
    status = request.args.get('status', None)
    keyword = request.args.get('keyword', '')
    
    query = KpiRule.query
    
    if keyword:
        query = query.filter(
            (KpiRule.name.contains(keyword)) |
            (KpiRule.description.contains(keyword))
        )
    
    if position_id:
        query = query.filter(KpiRule.position_id == position_id)
    
    if indicator_id:
        query = query.filter(KpiRule.indicator_id == indicator_id)
    
    if status:
        query = query.filter(KpiRule.status == KpiRuleStatus(status))
    
    pagination = query.order_by(KpiRule.position_id, KpiRule.sort_order).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [rule.to_dict() for rule in pagination.items]
    }), 200


@kpi_bp.route('/rules/<int:rule_id>', methods=['GET'])
@jwt_required()
def get_kpi_rule(rule_id):
    rule = KpiRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': 'KPI规则不存在'}), 404
    
    return jsonify(rule.to_dict()), 200


@kpi_bp.route('/rules', methods=['POST'])
@admin_required
def create_kpi_rule():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'position_id', 'indicator_id', 'weight']
    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    position = Position.query.get(data['position_id'])
    if not position:
        return jsonify({'error': '岗位不存在'}), 404
    
    indicator = Indicator.query.get(data['indicator_id'])
    if not indicator:
        return jsonify({'error': '指标不存在'}), 404
    
    rule = KpiRule(
        name=data['name'],
        description=data.get('description'),
        position_id=data['position_id'],
        indicator_id=data['indicator_id'],
        weight=data['weight'],
        target_value=data.get('target_value'),
        minimum_value=data.get('minimum_value'),
        excellent_value=data.get('excellent_value'),
        score_criteria=data.get('score_criteria'),
        evaluation_method=data.get('evaluation_method'),
        is_mandatory=data.get('is_mandatory', True),
        sort_order=data.get('sort_order', 0),
        status=KpiRuleStatus(data['status']) if data.get('status') else KpiRuleStatus.DRAFT,
        effective_date=data.get('effective_date'),
        expire_date=data.get('expire_date'),
        created_by=identity
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify(rule.to_dict()), 201


@kpi_bp.route('/rules/<int:rule_id>', methods=['PUT'])
@admin_required
def update_kpi_rule(rule_id):
    rule = KpiRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': 'KPI规则不存在'}), 404
    
    data = request.get_json()
    
    update_fields = [
        'name', 'description', 'weight', 'target_value', 'minimum_value',
        'excellent_value', 'score_criteria', 'evaluation_method',
        'is_mandatory', 'sort_order', 'effective_date', 'expire_date'
    ]
    for field in update_fields:
        if field in data:
            setattr(rule, field, data[field])
    
    if 'position_id' in data:
        position = Position.query.get(data['position_id'])
        if not position:
            return jsonify({'error': '岗位不存在'}), 404
        rule.position_id = data['position_id']
    
    if 'indicator_id' in data:
        indicator = Indicator.query.get(data['indicator_id'])
        if not indicator:
            return jsonify({'error': '指标不存在'}), 404
        rule.indicator_id = data['indicator_id']
    
    if 'status' in data:
        rule.status = KpiRuleStatus(data['status'])
    
    db.session.commit()
    
    return jsonify(rule.to_dict()), 200


@kpi_bp.route('/rules/<int:rule_id>', methods=['DELETE'])
@admin_required
def delete_kpi_rule(rule_id):
    rule = KpiRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': 'KPI规则不存在'}), 404
    
    db.session.delete(rule)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@kpi_bp.route('/rules/position/<int:position_id>', methods=['GET'])
@jwt_required()
def get_kpi_rules_by_position(position_id):
    position = Position.query.get(position_id)
    if not position:
        return jsonify({'error': '岗位不存在'}), 404
    
    rules = KpiRule.query.filter_by(
        position_id=position_id,
        status=KpiRuleStatus.ACTIVE
    ).order_by(KpiRule.sort_order).all()
    
    return jsonify([rule.to_dict() for rule in rules]), 200


@kpi_bp.route('/rules/batch', methods=['POST'])
@admin_required
def batch_create_kpi_rules():
    identity = get_jwt_identity()
    data = request.get_json()
    
    if 'rules' not in data or not isinstance(data['rules'], list):
        return jsonify({'error': 'rules参数必须是数组'}), 400
    
    position_id = data.get('position_id')
    if not position_id:
        return jsonify({'error': 'position_id不能为空'}), 400
    
    position = Position.query.get(position_id)
    if not position:
        return jsonify({'error': '岗位不存在'}), 404
    
    created_rules = []
    for rule_data in data['rules']:
        required_fields = ['name', 'indicator_id', 'weight']
        for field in required_fields:
            if field not in rule_data or rule_data[field] is None:
                return jsonify({'error': f'规则缺少必填字段: {field}'}), 400
        
        indicator = Indicator.query.get(rule_data['indicator_id'])
        if not indicator:
            return jsonify({'error': f'指标不存在: {rule_data["indicator_id"]}'}), 404
        
        rule = KpiRule(
            name=rule_data['name'],
            description=rule_data.get('description'),
            position_id=position_id,
            indicator_id=rule_data['indicator_id'],
            weight=rule_data['weight'],
            target_value=rule_data.get('target_value'),
            minimum_value=rule_data.get('minimum_value'),
            excellent_value=rule_data.get('excellent_value'),
            score_criteria=rule_data.get('score_criteria'),
            evaluation_method=rule_data.get('evaluation_method'),
            is_mandatory=rule_data.get('is_mandatory', True),
            sort_order=rule_data.get('sort_order', 0),
            status=KpiRuleStatus.ACTIVE,
            created_by=identity
        )
        db.session.add(rule)
        created_rules.append(rule)
    
    db.session.commit()
    
    return jsonify([rule.to_dict() for rule in created_rules]), 201
