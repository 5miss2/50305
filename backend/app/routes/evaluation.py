from datetime import datetime, date
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Evaluation, EvaluationTemplate, EvaluationItem, EvaluationResult, KpiRule, Position, Department
from app.models.evaluation import EvaluationPeriodType, EvaluationStatus, EvaluationType
from app.models.user import UserStatus
from app.routes.system import admin_required

evaluation_bp = Blueprint('evaluation', __name__)


@evaluation_bp.route('/templates', methods=['GET'])
@jwt_required()
def get_templates():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    keyword = request.args.get('keyword', '')
    position_id = request.args.get('position_id', None, type=int)
    is_active = request.args.get('is_active', None, type=bool)
    
    query = EvaluationTemplate.query
    
    if keyword:
        query = query.filter(
            (EvaluationTemplate.name.contains(keyword)) |
            (EvaluationTemplate.description.contains(keyword))
        )
    
    if position_id:
        query = query.filter(EvaluationTemplate.position_id == position_id)
    
    if is_active is not None:
        query = query.filter(EvaluationTemplate.is_active == is_active)
    
    pagination = query.order_by(EvaluationTemplate.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [template.to_dict() for template in pagination.items]
    }), 200


@evaluation_bp.route('/templates/<int:template_id>', methods=['GET'])
@jwt_required()
def get_template(template_id):
    template = EvaluationTemplate.query.get(template_id)
    
    if not template:
        return jsonify({'error': '考评模板不存在'}), 404
    
    result = template.to_dict()
    result['items'] = [item.to_dict() for item in template.evaluation_items]
    
    return jsonify(result), 200


@evaluation_bp.route('/templates', methods=['POST'])
@admin_required
def create_template():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'period_type']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    template = EvaluationTemplate(
        name=data['name'],
        description=data.get('description'),
        period_type=EvaluationPeriodType(data['period_type']),
        type=EvaluationType(data['type']) if data.get('type') else EvaluationType.REGULAR,
        position_id=data.get('position_id'),
        department_id=data.get('department_id'),
        is_active=data.get('is_active', True),
        is_default=data.get('is_default', False),
        created_by=identity
    )
    
    db.session.add(template)
    db.session.flush()
    
    if 'items' in data and isinstance(data['items'], list):
        for idx, item_data in enumerate(data['items']):
            item = EvaluationItem(
                template_id=template.id,
                indicator_id=item_data.get('indicator_id'),
                name=item_data['name'],
                description=item_data.get('description'),
                weight=item_data.get('weight', 1.0),
                score_range_min=item_data.get('score_range_min', 0),
                score_range_max=item_data.get('score_range_max', 100),
                evaluation_method=item_data.get('evaluation_method'),
                score_criteria=item_data.get('score_criteria'),
                sort_order=idx,
                is_mandatory=item_data.get('is_mandatory', True)
            )
            db.session.add(item)
    
    db.session.commit()
    
    result = template.to_dict()
    result['items'] = [item.to_dict() for item in template.evaluation_items]
    
    return jsonify(result), 201


@evaluation_bp.route('/templates/<int:template_id>', methods=['PUT'])
@admin_required
def update_template(template_id):
    template = EvaluationTemplate.query.get(template_id)
    
    if not template:
        return jsonify({'error': '考评模板不存在'}), 404
    
    data = request.get_json()
    
    update_fields = ['name', 'description', 'position_id', 'department_id', 'is_active', 'is_default']
    for field in update_fields:
        if field in data:
            setattr(template, field, data[field])
    
    if 'period_type' in data:
        template.period_type = EvaluationPeriodType(data['period_type'])
    if 'type' in data:
        template.type = EvaluationType(data['type'])
    
    if 'items' in data and isinstance(data['items'], list):
        for item in template.evaluation_items:
            db.session.delete(item)
        
        for idx, item_data in enumerate(data['items']):
            item = EvaluationItem(
                template_id=template.id,
                indicator_id=item_data.get('indicator_id'),
                name=item_data['name'],
                description=item_data.get('description'),
                weight=item_data.get('weight', 1.0),
                score_range_min=item_data.get('score_range_min', 0),
                score_range_max=item_data.get('score_range_max', 100),
                evaluation_method=item_data.get('evaluation_method'),
                score_criteria=item_data.get('score_criteria'),
                sort_order=idx,
                is_mandatory=item_data.get('is_mandatory', True)
            )
            db.session.add(item)
    
    db.session.commit()
    
    result = template.to_dict()
    result['items'] = [item.to_dict() for item in template.evaluation_items]
    
    return jsonify(result), 200


@evaluation_bp.route('/templates/<int:template_id>', methods=['DELETE'])
@admin_required
def delete_template(template_id):
    template = EvaluationTemplate.query.get(template_id)
    
    if not template:
        return jsonify({'error': '考评模板不存在'}), 404
    
    if template.evaluations:
        return jsonify({'error': '该模板已被使用，无法删除'}), 400
    
    db.session.delete(template)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@evaluation_bp.route('/evaluations', methods=['GET'])
@jwt_required()
def get_evaluations():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    keyword = request.args.get('keyword', '')
    status = request.args.get('status', None)
    type = request.args.get('type', None)
    
    identity = get_jwt_identity()
    user = User.query.get(identity)
    
    query = Evaluation.query
    
    if keyword:
        query = query.filter(Evaluation.name.contains(keyword))
    
    if status:
        query = query.filter(Evaluation.status == EvaluationStatus(status))
    
    if type:
        query = query.filter(Evaluation.type == EvaluationType(type))
    
    pagination = query.order_by(Evaluation.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [ev.to_dict() for ev in pagination.items]
    }), 200


@evaluation_bp.route('/evaluations/<int:ev_id>', methods=['GET'])
@jwt_required()
def get_evaluation(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    result = evaluation.to_dict()
    if evaluation.template:
        result['template_items'] = [item.to_dict() for item in evaluation.template.evaluation_items]
    
    return jsonify(result), 200


@evaluation_bp.route('/evaluations', methods=['POST'])
@admin_required
def create_evaluation():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'period_type', 'period_start', 'period_end']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    evaluation = Evaluation(
        name=data['name'],
        description=data.get('description'),
        template_id=data.get('template_id'),
        period_type=EvaluationPeriodType(data['period_type']),
        type=EvaluationType(data['type']) if data.get('type') else EvaluationType.REGULAR,
        period_start=data['period_start'],
        period_end=data['period_end'],
        self_eval_start=data.get('self_eval_start'),
        self_eval_end=data.get('self_eval_end'),
        peer_eval_start=data.get('peer_eval_start'),
        peer_eval_end=data.get('peer_eval_end'),
        manager_eval_start=data.get('manager_eval_start'),
        manager_eval_end=data.get('manager_eval_end'),
        department_id=data.get('department_id'),
        target_department_ids=data.get('target_department_ids'),
        target_position_ids=data.get('target_position_ids'),
        target_employee_ids=data.get('target_employee_ids'),
        status=EvaluationStatus.DRAFT,
        created_by=identity
    )
    
    db.session.add(evaluation)
    db.session.commit()
    
    return jsonify(evaluation.to_dict()), 201


@evaluation_bp.route('/evaluations/<int:ev_id>', methods=['PUT'])
@admin_required
def update_evaluation(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    data = request.get_json()
    
    update_fields = [
        'name', 'description', 'template_id', 'period_start', 'period_end',
        'self_eval_start', 'self_eval_end', 'peer_eval_start', 'peer_eval_end',
        'manager_eval_start', 'manager_eval_end', 'department_id',
        'target_department_ids', 'target_position_ids', 'target_employee_ids'
    ]
    for field in update_fields:
        if field in data:
            setattr(evaluation, field, data[field])
    
    if 'period_type' in data:
        evaluation.period_type = EvaluationPeriodType(data['period_type'])
    if 'type' in data:
        evaluation.type = EvaluationType(data['type'])
    
    db.session.commit()
    
    return jsonify(evaluation.to_dict()), 200


@evaluation_bp.route('/evaluations/<int:ev_id>/publish', methods=['POST'])
@admin_required
def publish_evaluation(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status != EvaluationStatus.DRAFT:
        return jsonify({'error': '只能发布草稿状态的考评活动'}), 400
    
    employee_query = User.query.filter(User.status == UserStatus.ACTIVE)
    
    if evaluation.target_department_ids:
        employee_query = employee_query.filter(User.department_id.in_(evaluation.target_department_ids))
    
    if evaluation.target_position_ids:
        employee_query = employee_query.filter(User.position_id.in_(evaluation.target_position_ids))
    
    if evaluation.target_employee_ids:
        employee_query = employee_query.filter(User.id.in_(evaluation.target_employee_ids))
    
    employees = employee_query.all()
    
    for employee in employees:
        result = EvaluationResult(
            evaluation_id=evaluation.id,
            employee_id=employee.id,
            item_scores=None
        )
        db.session.add(result)
    
    evaluation.status = EvaluationStatus.PUBLISHED
    db.session.commit()
    
    return jsonify({
        'message': f'成功发布考评活动，共创建 {len(employees)} 条考评记录',
        'evaluation': evaluation.to_dict()
    }), 200


@evaluation_bp.route('/evaluations/<int:ev_id>/start-self-eval', methods=['POST'])
@admin_required
def start_self_eval(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status != EvaluationStatus.PUBLISHED:
        return jsonify({'error': '考评活动未发布'}), 400
    
    evaluation.status = EvaluationStatus.SELF_EVALUATING
    db.session.commit()
    
    return jsonify({
        'message': '自评阶段已开始',
        'evaluation': evaluation.to_dict()
    }), 200


@evaluation_bp.route('/my-evaluations', methods=['GET'])
@jwt_required()
def get_my_evaluations():
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    status = request.args.get('status', None)
    
    query = EvaluationResult.query.filter_by(employee_id=identity)
    
    if status:
        query = query.join(Evaluation).filter(Evaluation.status == EvaluationStatus(status))
    
    pagination = query.order_by(EvaluationResult.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [result.to_dict() for result in pagination.items]
    }), 200


@evaluation_bp.route('/my-evaluations/<int:result_id>', methods=['GET'])
@jwt_required()
def get_my_evaluation_detail(result_id):
    identity = get_jwt_identity()
    result = EvaluationResult.query.filter_by(id=result_id, employee_id=identity).first()
    
    if not result:
        return jsonify({'error': '考评记录不存在'}), 404
    
    return jsonify(result.to_dict()), 200


@evaluation_bp.route('/my-evaluations/<int:result_id>/self-evaluate', methods=['POST'])
@jwt_required()
def submit_self_evaluation(result_id):
    identity = get_jwt_identity()
    data = request.get_json()
    
    result = EvaluationResult.query.filter_by(id=result_id, employee_id=identity).first()
    
    if not result:
        return jsonify({'error': '考评记录不存在'}), 404
    
    evaluation = result.evaluation
    if evaluation.status != EvaluationStatus.SELF_EVALUATING:
        return jsonify({'error': '当前不是自评阶段'}), 400
    
    if 'item_scores' not in data:
        return jsonify({'error': '缺少评分数据'}), 400
    
    result.item_scores = data['item_scores']
    result.self_evaluation_remark = data.get('remark', '')
    result.self_evaluated_at = datetime.utcnow()
    result.is_submitted = True
    
    total_score = 0.0
    total_weight = 0.0
    
    if isinstance(data['item_scores'], list):
        for item in data['item_scores']:
            score = item.get('score', 0)
            weight = item.get('weight', 1.0)
            total_score += score * weight
            total_weight += weight
    
    if total_weight > 0:
        result.self_evaluation_score = round(total_score / total_weight, 2)
    
    db.session.commit()
    
    return jsonify(result.to_dict()), 200


@evaluation_bp.route('/subordinates-evaluations', methods=['GET'])
@jwt_required()
def get_subordinates_evaluations():
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    evaluation_id = request.args.get('evaluation_id', None, type=int)
    keyword = request.args.get('keyword', '')
    
    user = User.query.get(identity)
    subordinates = User.query.filter_by(manager_id=identity).all()
    subordinate_ids = [s.id for s in subordinates]
    
    if not subordinate_ids:
        return jsonify({
            'total': 0,
            'pages': 0,
            'current_page': page,
            'data': []
        }), 200
    
    query = EvaluationResult.query.filter(EvaluationResult.employee_id.in_(subordinate_ids))
    
    if evaluation_id:
        query = query.filter(EvaluationResult.evaluation_id == evaluation_id)
    
    if keyword:
        query = query.join(User, EvaluationResult.employee_id == User.id).filter(
            (User.real_name.contains(keyword)) |
            (User.employee_no.contains(keyword))
        )
    
    pagination = query.order_by(EvaluationResult.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [result.to_dict() for result in pagination.items]
    }), 200


@evaluation_bp.route('/subordinates-evaluations/<int:result_id>/manager-evaluate', methods=['POST'])
@jwt_required()
def submit_manager_evaluation(result_id):
    identity = get_jwt_identity()
    data = request.get_json()
    
    result = EvaluationResult.query.get(result_id)
    
    if not result:
        return jsonify({'error': '考评记录不存在'}), 404
    
    employee = User.query.get(result.employee_id)
    if not employee or employee.manager_id != identity:
        return jsonify({'error': '您没有权限考评该员工'}), 403
    
    evaluation = result.evaluation
    if evaluation.status != EvaluationStatus.MANAGER_EVALUATING:
        return jsonify({'error': '当前不是上级考评阶段'}), 400
    
    if 'item_scores' not in data and 'score' not in data:
        return jsonify({'error': '缺少评分数据'}), 400
    
    if 'item_scores' in data:
        result.item_scores = data['item_scores']
        
        total_score = 0.0
        total_weight = 0.0
        
        for item in data['item_scores']:
            score = item.get('score', 0)
            weight = item.get('weight', 1.0)
            total_score += score * weight
            total_weight += weight
        
        if total_weight > 0:
            result.manager_evaluation_score = round(total_score / total_weight, 2)
    else:
        result.manager_evaluation_score = data.get('score')
    
    result.manager_evaluation_remark = data.get('remark', '')
    result.manager_evaluated_at = datetime.utcnow()
    result.manager_id = identity
    
    db.session.commit()
    
    return jsonify(result.to_dict()), 200


@evaluation_bp.route('/evaluations/<int:ev_id>/results', methods=['GET'])
@jwt_required()
def get_evaluation_results(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    keyword = request.args.get('keyword', '')
    department_id = request.args.get('department_id', None, type=int)
    final_level = request.args.get('final_level', None)
    
    query = EvaluationResult.query.filter_by(evaluation_id=ev_id)
    
    if keyword:
        query = query.join(User, EvaluationResult.employee_id == User.id).filter(
            (User.real_name.contains(keyword)) |
            (User.employee_no.contains(keyword))
        )
    
    if department_id:
        query = query.join(User, EvaluationResult.employee_id == User.id).filter(
            User.department_id == department_id
        )
    
    if final_level:
        query = query.filter(EvaluationResult.final_level == final_level)
    
    pagination = query.order_by(EvaluationResult.final_score.desc().nullslast()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [result.to_dict() for result in pagination.items]
    }), 200


@evaluation_bp.route('/evaluations/<int:ev_id>/start-manager-eval', methods=['POST'])
@admin_required
def start_manager_eval(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status != EvaluationStatus.SELF_EVALUATING:
        return jsonify({'error': '考评活动不在自评阶段'}), 400
    
    evaluation.status = EvaluationStatus.MANAGER_EVALUATING
    db.session.commit()
    
    return jsonify({
        'message': '上级考评阶段已开始',
        'evaluation': evaluation.to_dict()
    }), 200


@evaluation_bp.route('/evaluations/<int:ev_id>/start-calibrating', methods=['POST'])
@admin_required
def start_calibrating(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status != EvaluationStatus.MANAGER_EVALUATING:
        return jsonify({'error': '考评活动不在上级考评阶段'}), 400
    
    evaluation.status = EvaluationStatus.CALIBRATING
    db.session.commit()
    
    return jsonify({
        'message': '校准阶段已开始',
        'evaluation': evaluation.to_dict()
    }), 200


@evaluation_bp.route('/evaluations/<int:ev_id>/cancel', methods=['POST'])
@admin_required
def cancel_evaluation(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status == EvaluationStatus.COMPLETED:
        return jsonify({'error': '已完成的考评活动无法取消'}), 400
    
    evaluation.status = EvaluationStatus.CANCELLED
    db.session.commit()
    
    return jsonify({
        'message': '考评活动已取消',
        'evaluation': evaluation.to_dict()
    }), 200


@evaluation_bp.route('/period-types', methods=['GET'])
@jwt_required()
def get_period_types():
    type_labels = {
        EvaluationPeriodType.MONTHLY: '月度',
        EvaluationPeriodType.QUARTERLY: '季度',
        EvaluationPeriodType.HALF_YEARLY: '半年',
        EvaluationPeriodType.YEARLY: '年度',
        EvaluationPeriodType.CUSTOM: '自定义'
    }
    return jsonify([
        {'value': t.value, 'label': type_labels[t]}
        for t in EvaluationPeriodType
    ]), 200


@evaluation_bp.route('/evaluation-types', methods=['GET'])
@jwt_required()
def get_evaluation_types():
    type_labels = {
        EvaluationType.REGULAR: '常规考评',
        EvaluationType.PROMOTION: '晋升考评',
        EvaluationType.PROBATION: '试用期考评',
        EvaluationType.ANNUAL: '年度考评'
    }
    return jsonify([
        {'value': t.value, 'label': type_labels[t]}
        for t in EvaluationType
    ]), 200


@evaluation_bp.route('/statuses', methods=['GET'])
@jwt_required()
def get_statuses():
    status_labels = {
        EvaluationStatus.DRAFT: '草稿',
        EvaluationStatus.PUBLISHED: '已发布',
        EvaluationStatus.SELF_EVALUATING: '自评中',
        EvaluationStatus.PEER_EVALUATING: '互评中',
        EvaluationStatus.MANAGER_EVALUATING: '上级考评中',
        EvaluationStatus.CALIBRATING: '校准中',
        EvaluationStatus.COMPLETED: '已完成',
        EvaluationStatus.CANCELLED: '已取消'
    }
    return jsonify([
        {'value': s.value, 'label': status_labels[s]}
        for s in EvaluationStatus
    ]), 200
