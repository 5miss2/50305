from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, EvaluationResult, Evaluation, PerformanceLevel, LevelDistribution
from app.models.performance_level import LevelType
from app.routes.system import admin_required

result_bp = Blueprint('result', __name__)


@result_bp.route('/levels', methods=['GET'])
@jwt_required()
def get_performance_levels():
    levels = PerformanceLevel.query.filter_by(is_active=True).order_by(PerformanceLevel.sort_order).all()
    return jsonify([level.to_dict() for level in levels]), 200


@result_bp.route('/levels', methods=['POST'])
@admin_required
def create_performance_level():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'code', 'type', 'score_min', 'score_max']
    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    if PerformanceLevel.query.filter_by(code=data['code']).first():
        return jsonify({'error': '等级编码已存在'}), 400
    
    level = PerformanceLevel(
        name=data['name'],
        code=data['code'],
        type=LevelType(data['type']),
        description=data.get('description'),
        score_min=data['score_min'],
        score_max=data['score_max'],
        color=data.get('color', '#000000'),
        sort_order=data.get('sort_order', 0),
        is_active=data.get('is_active', True),
        created_by=identity
    )
    
    db.session.add(level)
    db.session.commit()
    
    return jsonify(level.to_dict()), 201


@result_bp.route('/levels/<int:level_id>', methods=['PUT'])
@admin_required
def update_performance_level(level_id):
    level = PerformanceLevel.query.get(level_id)
    
    if not level:
        return jsonify({'error': '绩效等级不存在'}), 404
    
    data = request.get_json()
    
    if 'code' in data and data['code'] != level.code:
        if PerformanceLevel.query.filter_by(code=data['code']).first():
            return jsonify({'error': '等级编码已存在'}), 400
        level.code = data['code']
    
    update_fields = ['name', 'description', 'score_min', 'score_max', 'color', 'sort_order', 'is_active']
    for field in update_fields:
        if field in data:
            setattr(level, field, data[field])
    
    if 'type' in data:
        level.type = LevelType(data['type'])
    
    db.session.commit()
    
    return jsonify(level.to_dict()), 200


@result_bp.route('/levels/<int:level_id>', methods=['DELETE'])
@admin_required
def delete_performance_level(level_id):
    level = PerformanceLevel.query.get(level_id)
    
    if not level:
        return jsonify({'error': '绩效等级不存在'}), 404
    
    db.session.delete(level)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@result_bp.route('/levels/types', methods=['GET'])
@jwt_required()
def get_level_types():
    type_labels = {
        LevelType.EXCELLENT: '优秀',
        LevelType.GOOD: '良好',
        LevelType.QUALIFIED: '合格',
        LevelType.NEEDS_IMPROVEMENT: '待改进',
        LevelType.UNSATISFACTORY: '不合格'
    }
    return jsonify([
        {'value': t.value, 'label': type_labels[t]}
        for t in LevelType
    ]), 200


@result_bp.route('/distributions', methods=['GET'])
@jwt_required()
def get_distributions():
    evaluation_id = request.args.get('evaluation_id', None, type=int)
    department_id = request.args.get('department_id', None, type=int)
    
    query = LevelDistribution.query
    
    if evaluation_id:
        query = query.filter(LevelDistribution.evaluation_id == evaluation_id)
    
    if department_id:
        query = query.filter(LevelDistribution.department_id == department_id)
    
    distributions = query.order_by(LevelDistribution.id).all()
    
    return jsonify([dist.to_dict() for dist in distributions]), 200


@result_bp.route('/distributions', methods=['POST'])
@admin_required
def create_distribution():
    identity = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'performance_level_id']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field}不能为空'}), 400
    
    distribution = LevelDistribution(
        name=data['name'],
        description=data.get('description'),
        evaluation_id=data.get('evaluation_id'),
        department_id=data.get('department_id'),
        performance_level_id=data['performance_level_id'],
        min_percentage=data.get('min_percentage', 0),
        max_percentage=data.get('max_percentage', 100),
        target_percentage=data.get('target_percentage'),
        min_count=data.get('min_count'),
        max_count=data.get('max_count'),
        is_mandatory=data.get('is_mandatory', False),
        created_by=identity
    )
    
    db.session.add(distribution)
    db.session.commit()
    
    return jsonify(distribution.to_dict()), 201


@result_bp.route('/distributions/<int:dist_id>', methods=['PUT'])
@admin_required
def update_distribution(dist_id):
    distribution = LevelDistribution.query.get(dist_id)
    
    if not distribution:
        return jsonify({'error': '分布规则不存在'}), 404
    
    data = request.get_json()
    
    update_fields = [
        'name', 'description', 'evaluation_id', 'department_id',
        'performance_level_id', 'min_percentage', 'max_percentage',
        'target_percentage', 'min_count', 'max_count', 'is_mandatory'
    ]
    for field in update_fields:
        if field in data:
            setattr(distribution, field, data[field])
    
    db.session.commit()
    
    return jsonify(distribution.to_dict()), 200


@result_bp.route('/distributions/<int:dist_id>', methods=['DELETE'])
@admin_required
def delete_distribution(dist_id):
    distribution = LevelDistribution.query.get(dist_id)
    
    if not distribution:
        return jsonify({'error': '分布规则不存在'}), 404
    
    db.session.delete(distribution)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@result_bp.route('/evaluations/<int:ev_id>/calculate-levels', methods=['POST'])
@admin_required
def calculate_levels(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    results = EvaluationResult.query.filter_by(evaluation_id=ev_id).all()
    
    if not results:
        return jsonify({'error': '没有考评结果数据'}), 400
    
    levels = PerformanceLevel.query.filter_by(is_active=True).order_by(PerformanceLevel.score_min.desc()).all()
    
    if not levels:
        return jsonify({'error': '请先配置绩效等级'}), 400
    
    updated_count = 0
    for result in results:
        score = None
        if result.manager_evaluation_score is not None:
            score = result.manager_evaluation_score
        elif result.self_evaluation_score is not None:
            score = result.self_evaluation_score
        
        if score is None:
            continue
        
        result.final_score = score
        
        for level in levels:
            if level.score_min <= score <= level.score_max:
                result.final_level = level.code
                break
        
        updated_count += 1
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功计算 {updated_count} 条考评记录的绩效等级',
        'evaluation_id': ev_id
    }), 200


@result_bp.route('/results/<int:result_id>/calibrate', methods=['POST'])
@admin_required
def calibrate_result(result_id):
    identity = get_jwt_identity()
    data = request.get_json()
    
    result = EvaluationResult.query.get(result_id)
    
    if not result:
        return jsonify({'error': '考评记录不存在'}), 404
    
    if 'calibration_score' not in data and 'calibration_remark' not in data and 'final_level' not in data:
        return jsonify({'error': '请提供校准数据'}), 400
    
    if 'calibration_score' in data:
        result.calibration_score = data['calibration_score']
        result.final_score = data['calibration_score']
        
        if 'final_level' not in data:
            levels = PerformanceLevel.query.filter_by(is_active=True).order_by(PerformanceLevel.score_min.desc()).all()
            for level in levels:
                if level.score_min <= data['calibration_score'] <= level.score_max:
                    result.final_level = level.code
                    break
    
    if 'final_level' in data:
        result.final_level = data['final_level']
    
    if 'calibration_remark' in data:
        result.calibration_remark = data['calibration_remark']
    
    result.calibrated_by = identity
    result.calibrated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify(result.to_dict()), 200


@result_bp.route('/evaluations/<int:ev_id>/check-distribution', methods=['GET'])
@jwt_required()
def check_distribution(ev_id):
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    results = EvaluationResult.query.filter_by(evaluation_id=ev_id).all()
    
    if not results:
        return jsonify({'error': '没有考评结果数据'}), 400
    
    total_count = len(results)
    level_counts = {}
    
    for result in results:
        if result.final_level:
            level_counts[result.final_level] = level_counts.get(result.final_level, 0) + 1
    
    distributions = LevelDistribution.query.filter_by(evaluation_id=ev_id).all()
    
    distribution_check = []
    for dist in distributions:
        actual_count = level_counts.get(dist.performance_level.code, 0)
        actual_percentage = (actual_count / total_count * 100) if total_count > 0 else 0
        
        is_compliant = True
        issues = []
        
        if dist.min_percentage is not None and actual_percentage < dist.min_percentage:
            is_compliant = False
            issues.append(f'实际占比({actual_percentage:.1f}%)低于最低要求({dist.min_percentage}%)')
        
        if dist.max_percentage is not None and actual_percentage > dist.max_percentage:
            is_compliant = False
            issues.append(f'实际占比({actual_percentage:.1f}%)超过最高限制({dist.max_percentage}%)')
        
        if dist.min_count is not None and actual_count < dist.min_count:
            is_compliant = False
            issues.append(f'实际人数({actual_count})低于最低要求({dist.min_count}人)')
        
        if dist.max_count is not None and actual_count > dist.max_count:
            is_compliant = False
            issues.append(f'实际人数({actual_count})超过最高限制({dist.max_count}人)')
        
        distribution_check.append({
            'level_id': dist.performance_level_id,
            'level_name': dist.performance_level.name,
            'level_code': dist.performance_level.code,
            'actual_count': actual_count,
            'actual_percentage': round(actual_percentage, 1),
            'min_percentage': dist.min_percentage,
            'max_percentage': dist.max_percentage,
            'min_count': dist.min_count,
            'max_count': dist.max_count,
            'is_compliant': is_compliant,
            'issues': issues
        })
    
    return jsonify({
        'total_count': total_count,
        'level_counts': level_counts,
        'distribution_check': distribution_check,
        'all_compliant': all(check['is_compliant'] for check in distribution_check)
    }), 200


@result_bp.route('/evaluations/<int:ev_id>/complete', methods=['POST'])
@admin_required
def complete_evaluation(ev_id):
    from app.models.evaluation import EvaluationStatus
    
    evaluation = Evaluation.query.get(ev_id)
    
    if not evaluation:
        return jsonify({'error': '考评活动不存在'}), 404
    
    if evaluation.status not in [EvaluationStatus.CALIBRATING, EvaluationStatus.MANAGER_EVALUATING]:
        return jsonify({'error': '考评活动状态不正确'}), 400
    
    evaluation.status = EvaluationStatus.COMPLETED
    db.session.commit()
    
    return jsonify({
        'message': '考评活动已完成',
        'evaluation': evaluation.to_dict()
    }), 200


@result_bp.route('/results/<int:result_id>', methods=['GET'])
@jwt_required()
def get_result_detail(result_id):
    result = EvaluationResult.query.get(result_id)
    
    if not result:
        return jsonify({'error': '考评记录不存在'}), 404
    
    return jsonify(result.to_dict()), 200
