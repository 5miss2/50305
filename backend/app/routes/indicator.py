from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Indicator
from app.models.indicator import IndicatorType, IndicatorCategory, IndicatorStatus
from app.routes.system import admin_required

indicator_bp = Blueprint('indicator', __name__)


@indicator_bp.route('/indicators', methods=['GET'])
@jwt_required()
def get_indicators():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    keyword = request.args.get('keyword', '')
    type = request.args.get('type', None)
    category = request.args.get('category', None)
    status = request.args.get('status', None)
    is_core = request.args.get('is_core', None, type=bool)
    
    query = Indicator.query
    
    if keyword:
        query = query.filter(
            (Indicator.name.contains(keyword)) |
            (Indicator.code.contains(keyword)) |
            (Indicator.description.contains(keyword))
        )
    
    if type:
        query = query.filter(Indicator.type == IndicatorType(type))
    
    if category:
        query = query.filter(Indicator.category == IndicatorCategory(category))
    
    if status:
        query = query.filter(Indicator.status == IndicatorStatus(status))
    
    if is_core is not None:
        query = query.filter(Indicator.is_core == is_core)
    
    pagination = query.order_by(Indicator.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [ind.to_dict() for ind in pagination.items]
    }), 200


@indicator_bp.route('/indicators/<int:ind_id>', methods=['GET'])
@jwt_required()
def get_indicator(ind_id):
    ind = Indicator.query.get(ind_id)
    
    if not ind:
        return jsonify({'error': '指标不存在'}), 404
    
    return jsonify(ind.to_dict()), 200


@indicator_bp.route('/indicators', methods=['POST'])
@admin_required
def create_indicator():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'code']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    if Indicator.query.filter_by(code=data['code']).first():
        return jsonify({'error': '指标编码已存在'}), 400
    
    indicator = Indicator(
        name=data['name'],
        code=data['code'],
        description=data.get('description'),
        type=IndicatorType(data['type']) if data.get('type') else IndicatorType.QUANTITATIVE,
        category=IndicatorCategory(data['category']) if data.get('category') else IndicatorCategory.OTHER,
        unit=data.get('unit'),
        target_value=data.get('target_value'),
        threshold_value=data.get('threshold_value'),
        calculation_method=data.get('calculation_method'),
        evaluation_standard=data.get('evaluation_standard'),
        score_range_min=data.get('score_range_min', 0),
        score_range_max=data.get('score_range_max', 100),
        is_core=data.get('is_core', False),
        weight=data.get('weight', 1.0),
        status=IndicatorStatus(data['status']) if data.get('status') else IndicatorStatus.DRAFT,
        created_by=identity
    )
    
    db.session.add(indicator)
    db.session.commit()
    
    return jsonify(indicator.to_dict()), 201


@indicator_bp.route('/indicators/<int:ind_id>', methods=['PUT'])
@admin_required
def update_indicator(ind_id):
    indicator = Indicator.query.get(ind_id)
    
    if not indicator:
        return jsonify({'error': '指标不存在'}), 404
    
    data = request.get_json()
    
    if 'code' in data and data['code'] != indicator.code:
        if Indicator.query.filter_by(code=data['code']).first():
            return jsonify({'error': '指标编码已存在'}), 400
        indicator.code = data['code']
    
    update_fields = [
        'name', 'description', 'unit', 'target_value', 'threshold_value',
        'calculation_method', 'evaluation_standard', 'score_range_min',
        'score_range_max', 'is_core', 'weight'
    ]
    for field in update_fields:
        if field in data:
            setattr(indicator, field, data[field])
    
    if 'type' in data:
        indicator.type = IndicatorType(data['type'])
    if 'category' in data:
        indicator.category = IndicatorCategory(data['category'])
    if 'status' in data:
        indicator.status = IndicatorStatus(data['status'])
    
    db.session.commit()
    
    return jsonify(indicator.to_dict()), 200


@indicator_bp.route('/indicators/<int:ind_id>', methods=['DELETE'])
@admin_required
def delete_indicator(ind_id):
    indicator = Indicator.query.get(ind_id)
    
    if not indicator:
        return jsonify({'error': '指标不存在'}), 404
    
    if indicator.kpi_rules:
        return jsonify({'error': '该指标已被使用，无法删除'}), 400
    
    db.session.delete(indicator)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@indicator_bp.route('/indicators/types', methods=['GET'])
@jwt_required()
def get_indicator_types():
    return jsonify([
        {'value': t.value, 'label': '定量指标' if t == IndicatorType.QUANTITATIVE else '定性指标'}
        for t in IndicatorType
    ]), 200


@indicator_bp.route('/indicators/categories', methods=['GET'])
@jwt_required()
def get_indicator_categories():
    category_labels = {
        IndicatorCategory.FINANCIAL: '财务维度',
        IndicatorCategory.CUSTOMER: '客户维度',
        IndicatorCategory.INTERNAL_PROCESS: '内部流程',
        IndicatorCategory.LEARNING_GROWTH: '学习成长',
        IndicatorCategory.OTHER: '其他'
    }
    return jsonify([
        {'value': c.value, 'label': category_labels[c]}
        for c in IndicatorCategory
    ]), 200
