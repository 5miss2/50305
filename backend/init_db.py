from app import create_app, db
from app.models import User, Department, Position, Indicator, PerformanceLevel
from app.models.user import UserRole, UserStatus
from app.models.indicator import IndicatorType, IndicatorCategory, IndicatorStatus
from app.models.performance_level import LevelType

app = create_app('development')


def init_database():
    with app.app_context():
        print('正在创建数据库表...')
        db.create_all()
        print('数据库表创建完成')
        
        print('正在初始化基础数据...')
        
        if not Department.query.filter_by(code='HQ').first():
            dept = Department(
                name='总公司',
                code='HQ',
                description='总公司',
                sort_order=0,
                is_active=True
            )
            db.session.add(dept)
            db.session.flush()
            
            sub_depts = [
                {'name': '人力资源部', 'code': 'HR', 'description': '人力资源管理', 'sort_order': 1},
                {'name': '技术部', 'code': 'TECH', 'description': '技术研发', 'sort_order': 2},
                {'name': '市场部', 'code': 'MARKET', 'description': '市场营销', 'sort_order': 3},
                {'name': '财务部', 'code': 'FIN', 'description': '财务管理', 'sort_order': 4},
            ]
            
            for sub in sub_depts:
                sd = Department(
                    name=sub['name'],
                    code=sub['code'],
                    description=sub['description'],
                    parent_id=dept.id,
                    sort_order=sub['sort_order'],
                    is_active=True
                )
                db.session.add(sd)
        
        if not Position.query.filter_by(code='CEO').first():
            positions = [
                {'name': '总经理', 'code': 'CEO', 'level': 1, 'sort_order': 1},
                {'name': '部门经理', 'code': 'MGR', 'level': 2, 'sort_order': 2},
                {'name': '主管', 'code': 'SUP', 'level': 3, 'sort_order': 3},
                {'name': '员工', 'code': 'EMP', 'level': 4, 'sort_order': 4},
            ]
            
            for pos in positions:
                p = Position(
                    name=pos['name'],
                    code=pos['code'],
                    level=pos['level'],
                    sort_order=pos['sort_order'],
                    is_active=True
                )
                db.session.add(p)
        
        if not Indicator.query.filter_by(code='KPI001').first():
            indicators = [
                {
                    'name': '工作任务完成率',
                    'code': 'KPI001',
                    'description': '评估周期内完成的工作任务占总任务的比例',
                    'type': IndicatorType.QUANTITATIVE,
                    'category': IndicatorCategory.INTERNAL_PROCESS,
                    'unit': '%',
                    'target_value': 100,
                    'threshold_value': 80,
                    'is_core': True,
                    'weight': 1.0,
                    'status': IndicatorStatus.ACTIVE
                },
                {
                    'name': '工作质量',
                    'code': 'KPI002',
                    'description': '工作成果的质量评价',
                    'type': IndicatorType.QUALITATIVE,
                    'category': IndicatorCategory.INTERNAL_PROCESS,
                    'is_core': True,
                    'weight': 1.0,
                    'status': IndicatorStatus.ACTIVE
                },
                {
                    'name': '团队协作',
                    'code': 'KPI003',
                    'description': '与团队成员协作的表现',
                    'type': IndicatorType.QUALITATIVE,
                    'category': IndicatorCategory.LEARNING_GROWTH,
                    'is_core': False,
                    'weight': 0.8,
                    'status': IndicatorStatus.ACTIVE
                },
                {
                    'name': '学习成长',
                    'code': 'KPI004',
                    'description': '个人能力提升和学习情况',
                    'type': IndicatorType.QUALITATIVE,
                    'category': IndicatorCategory.LEARNING_GROWTH,
                    'is_core': False,
                    'weight': 0.8,
                    'status': IndicatorStatus.ACTIVE
                },
            ]
            
            for ind in indicators:
                i = Indicator(**ind)
                db.session.add(i)
        
        if not PerformanceLevel.query.filter_by(code='S').first():
            levels = [
                {
                    'name': '优秀',
                    'code': 'S',
                    'type': LevelType.EXCELLENT,
                    'description': '表现远超预期',
                    'score_min': 90,
                    'score_max': 100,
                    'color': '#FFD700',
                    'sort_order': 1,
                    'is_active': True
                },
                {
                    'name': '良好',
                    'code': 'A',
                    'type': LevelType.GOOD,
                    'description': '表现超出预期',
                    'score_min': 80,
                    'score_max': 89.99,
                    'color': '#00BFFF',
                    'sort_order': 2,
                    'is_active': True
                },
                {
                    'name': '合格',
                    'code': 'B',
                    'type': LevelType.QUALIFIED,
                    'description': '表现达到预期',
                    'score_min': 70,
                    'score_max': 79.99,
                    'color': '#32CD32',
                    'sort_order': 3,
                    'is_active': True
                },
                {
                    'name': '待改进',
                    'code': 'C',
                    'type': LevelType.NEEDS_IMPROVEMENT,
                    'description': '表现部分未达预期',
                    'score_min': 60,
                    'score_max': 69.99,
                    'color': '#FFA500',
                    'sort_order': 4,
                    'is_active': True
                },
                {
                    'name': '不合格',
                    'code': 'D',
                    'type': LevelType.UNSATISFACTORY,
                    'description': '表现未达预期',
                    'score_min': 0,
                    'score_max': 59.99,
                    'color': '#FF4500',
                    'sort_order': 5,
                    'is_active': True
                },
            ]
            
            for lvl in levels:
                pl = PerformanceLevel(**lvl)
                db.session.add(pl)
        
        if not User.query.filter_by(username='admin').first():
            ceo_pos = Position.query.filter_by(code='CEO').first()
            
            admin = User(
                username='admin',
                real_name='系统管理员',
                employee_no='ADMIN001',
                email='admin@company.com',
                phone='13800000000',
                role=UserRole.ADMIN,
                status=UserStatus.ACTIVE,
                position_id=ceo_pos.id if ceo_pos else None
            )
            admin.password = 'admin123'
            db.session.add(admin)
            
            hr = User(
                username='hr',
                real_name='人事专员',
                employee_no='HR001',
                email='hr@company.com',
                phone='13800000001',
                role=UserRole.HR,
                status=UserStatus.ACTIVE
            )
            hr.password = 'hr123456'
            db.session.add(hr)
            
            emp = User(
                username='employee',
                real_name='测试员工',
                employee_no='EMP001',
                email='employee@company.com',
                phone='13800000002',
                role=UserRole.EMPLOYEE,
                status=UserStatus.ACTIVE
            )
            emp.password = '123456'
            db.session.add(emp)
        
        db.session.commit()
        print('基础数据初始化完成')
        print('')
        print('默认账号:')
        print('  管理员: admin / admin123')
        print('  人事: hr / hr123456')
        print('  员工: employee / 123456')


if __name__ == '__main__':
    init_database()
