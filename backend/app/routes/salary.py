from datetime import datetime, date
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, SalaryRule, SalaryCalculation, EvaluationResult, Evaluation, PerformanceLevel
from app.models.salary import BonusType, CalculationMethod
from app.routes.system import admin_required

salary_bp = Blueprint('salary', __name__)


@salary_bp.route('/rules', methods=['GET'])
@jwt_required()
def get_salary_rules():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    bonus_type = request.args.get('bonus_type', None)
    position_id = request.args.get('position_id', None, type=int)
    department_id = request.args.get('department_id', None, type=int)
    is_active = request.args.get('is_active', None, type=bool)
    
    query = SalaryRule.query
    
    if bonus_type:
        query = query.filter(SalaryRule.bonus_type == BonusType(bonus_type))
    
    if position_id:
        query = query.filter(SalaryRule.position_id == position_id)
    
    if department_id:
        query = query.filter(SalaryRule.department_id == department_id)
    
    if is_active is not None:
        query = query.filter(SalaryRule.is_active == is_active)
    
    pagination = query.order_by(SalaryRule.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [rule.to_dict() for rule in pagination.items]
    }), 200


@salary_bp.route('/rules/<int:rule_id>', methods=['GET'])
@jwt_required()
def get_salary_rule(rule_id):
    rule = SalaryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '薪资规则不存在'}), 404
    
    return jsonify(rule.to_dict()), 200


@salary_bp.route('/rules', methods=['POST'])
@admin_required
def create_salary_rule():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'bonus_type', 'calculation_method']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    rule = SalaryRule(
        name=data['name'],
        description=data.get('description'),
        bonus_type=BonusType(data['bonus_type']),
        calculation_method=CalculationMethod(data['calculation_method']),
        position_id=data.get('position_id'),
        department_id=data.get('department_id'),
        performance_level_id=data.get('performance_level_id'),
        fixed_amount=data.get('fixed_amount'),
        salary_percentage=data.get('salary_percentage'),
        score_multiplier=data.get('score_multiplier'),
        level_based_config=data.get('level_based_config'),
        effective_date=data.get('effective_date'),
        expire_date=data.get('expire_date'),
        is_active=data.get('is_active', True),
        created_by=identity
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify(rule.to_dict()), 201


@salary_bp.route('/rules/<int:rule_id>', methods=['PUT'])
@admin_required
def update_salary_rule(rule_id):
    rule = SalaryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '薪资规则不存在'}), 404
    
    data = request.get_json()
    
    update_fields = [
        'name', 'description', 'position_id', 'department_id',
        'performance_level_id', 'fixed_amount', 'salary_percentage',
        'score_multiplier', 'level_based_config', 'effective_date',
        'expire_date', 'is_active'
    ]
    for field in update_fields:
        if field in data:
            setattr(rule, field, data[field])
    
    if 'bonus_type' in data:
        rule.bonus_type = BonusType(data['bonus_type'])
    if 'calculation_method' in data:
        rule.calculation_method = CalculationMethod(data['calculation_method'])
    
    db.session.commit()
    
    return jsonify(rule.to_dict()), 200


@salary_bp.route('/rules/<int:rule_id>', methods=['DELETE'])
@admin_required
def delete_salary_rule(rule_id):
    rule = SalaryRule.query.get(rule_id)
    
    if not rule:
        return jsonify({'error': '薪资规则不存在'}), 404
    
    db.session.delete(rule)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@salary_bp.route('/rules/bonus-types', methods=['GET'])
@jwt_required()
def get_bonus_types():
    type_labels = {
        BonusType.PERFORMANCE_BONUS: '绩效奖金',
        BonusType.YEAR_END_BONUS: '年终奖',
        BonusType.SPECIAL_BONUS: '特别奖金'
    }
    return jsonify([
        {'value': t.value, 'label': type_labels[t]}
        for t in BonusType
    ]), 200


@salary_bp.route('/rules/calculation-methods', methods=['GET'])
@jwt_required()
def get_calculation_methods():
    method_labels = {
        CalculationMethod.FIXED_AMOUNT: '固定金额',
        CalculationMethod.PERCENTAGE_OF_SALARY: '薪资比例',
        CalculationMethod.SCORE_BASED: '分数基础',
        CalculationMethod.LEVEL_BASED: '等级基础'
    }
    return jsonify([
        {'value': m.value, 'label': method_labels[m]}
        for m in CalculationMethod
    ]), 200


@salary_bp.route('/calculations', methods=['GET'])
@jwt_required()
def get_calculations():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    employee_id = request.args.get('employee_id', None, type=int)
    salary_rule_id = request.args.get('salary_rule_id', None, type=int)
    evaluation_id = request.args.get('evaluation_id', None, type=int)
    is_paid = request.args.get('is_paid', None, type=bool)
    keyword = request.args.get('keyword', '')
    
    query = SalaryCalculation.query
    
    if employee_id:
        query = query.filter(SalaryCalculation.employee_id == employee_id)
    
    if salary_rule_id:
        query = query.filter(SalaryCalculation.salary_rule_id == salary_rule_id)
    
    if evaluation_id:
        query = query.filter(SalaryCalculation.evaluation_result_id.in_(
            db.session.query(EvaluationResult.id).filter_by(evaluation_id=evaluation_id)
        ))
    
    if is_paid is not None:
        query = query.filter(SalaryCalculation.is_paid == is_paid)
    
    if keyword:
        query = query.join(User, SalaryCalculation.employee_id == User.id).filter(
            (User.real_name.contains(keyword)) |
            (User.employee_no.contains(keyword))
        )
    
    pagination = query.order_by(SalaryCalculation.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [calc.to_dict() for calc in pagination.items]
    }), 200


@salary_bp.route('/calculations/<int:calc_id>', methods=['GET'])
@jwt_required()
def get_calculation(calc_id):
    calc = SalaryCalculation.query.get(calc_id)
    
    if not calc:
        return jsonify({'error': '薪资计算记录不存在'}), 404
    
    return jsonify(calc.to_dict()), 200


@salary_bp.route('/evaluations/<int:ev_id>/calculate-bonus', methods=['POST'])
@admin_required
def calculate_bonus(ev_id):
    from app.models.evaluation import EvaluationStatus
    
    identity = get_jwt_identity()
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status != EvaluationStatus.COMPLETED:
        return jsonify({'error': '考评活动未完成，无法计算奖金'}), 400
    
    results = EvaluationResult.query.filter_by(evaluation_id=ev_id).all()
    
    if not results:
        return jsonify({'error': '没有考评结果数据'}), 400
    
    active_rules = SalaryRule.query.filter_by(is_active=True).all()
    
    if not active_rules:
        return jsonify({'error': '请先配置薪资奖金规则'}), 400
    
    calculated_count = 0
    errors = []
    
    for result in results:
        if result.salary_bonus_calculated:
            continue
        
        try:
            bonus_amount = 0.0
            calculation_details = {}
            
            for rule in active_rules:
                rule_applicable = True
                
                if rule.position_id and result.employee.position_id != rule.position_id:
                    rule_applicable = False
                
                if rule.department_id and result.employee.department_id != rule.department_id:
                    rule_applicable = False
                
                if rule.performance_level_id:
                    level = PerformanceLevel.query.get(rule.performance_level_id)
                    if level and result.final_level != level.code:
                        rule_applicable = False
                
                if not rule_applicable:
                    continue
                
                rule_amount = 0.0
                
                if rule.calculation_method == CalculationMethod.FIXED_AMOUNT:
                    if rule.fixed_amount:
                        rule_amount = rule.fixed_amount
                
                elif rule.calculation_method == CalculationMethod.LEVEL_BASED:
                    if rule.level_based_config and result.final_level:
                        level_config = rule.level_based_config.get(result.final_level, {})
                        if 'amount' in level_config:
                            rule_amount = level_config['amount']
                        elif 'percentage' in level_config and result.employee:
                            pass
                
                elif rule.calculation_method == CalculationMethod.SCORE_BASED:
                    if rule.score_multiplier and result.final_score:
                        rule_amount = result.final_score * rule.score_multiplier
                
                bonus_amount += rule_amount
                calculation_details[rule.id] = {
                    'rule_name': rule.name,
                    'rule_id': rule.id,
                    'amount': rule_amount
                }
            
            if bonus_amount > 0:
                result.salary_bonus_amount = round(bonus_amount, 2)
                result.salary_bonus_calculated = True
                
                calc = SalaryCalculation(
                    salary_rule_id=None,
                    evaluation_result_id=result.id,
                    employee_id=result.employee_id,
                    base_salary=None,
                    performance_score=result.final_score,
                    performance_level=result.final_level,
                    calculated_amount=round(bonus_amount, 2),
                    calculation_details=calculation_details,
                    period_start=evaluation.period_start,
                    period_end=evaluation.period_end,
                    is_paid=False,
                    created_by=identity
                )
                db.session.add(calc)
                
                calculated_count += 1
        
        except Exception as e:
            errors.append({
                'employee_id': result.employee_id,
                'error': str(e)
            })
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功计算 {calculated_count} 条奖金记录',
        'calculated_count': calculated_count,
        'errors': errors,
        'evaluation_id': ev_id
    }), 200


@salary_bp.route('/calculations/<int:calc_id>/mark-paid', methods=['POST'])
@admin_required
def mark_calculation_paid(calc_id):
    identity = get_jwt_identity()
    calc = SalaryCalculation.query.get(calc_id)
    
    if not calc:
        return jsonify({'error': '薪资计算记录不存在'}), 404
    
    data = request.get_json() or {}
    
    calc.is_paid = True
    calc.paid_at = datetime.utcnow()
    calc.paid_by = identity
    if 'remark' in data:
        calc.remark = data['remark']
    
    db.session.commit()
    
    return jsonify(calc.to_dict()), 200


@salary_bp.route('/my-salary', methods=['GET'])
@jwt_required()
def get_my_salary():
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config['PER_PAGE'], type=int)
    is_paid = request.args.get('is_paid', None, type=bool)
    
    query = SalaryCalculation.query.filter_by(employee_id=identity)
    
    if is_paid is not None:
        query = query.filter(SalaryCalculation.is_paid == is_paid)
    
    pagination = query.order_by(SalaryCalculation.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'data': [calc.to_dict() for calc in pagination.items]
    }), 200


@salary_bp.route('/calculations/batch-mark-paid', methods=['POST'])
@admin_required
def batch_mark_paid():
    identity = get_jwt_identity()
    data = request.get_json()
    
    if 'calculation_ids' not in data or not isinstance(data['calculation_ids'], list):
        return jsonify({'error': 'calculation_ids必须是数组'}), 400
    
    updated_count = 0
    for calc_id in data['calculation_ids']:
        calc = SalaryCalculation.query.get(calc_id)
        if calc and not calc.is_paid:
            calc.is_paid = True
            calc.paid_at = datetime.utcnow()
            calc.paid_by = identity
            updated_count += 1
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功标记 {updated_count} 条记录为已发放',
        'updated_count': updated_count
    }), 200
