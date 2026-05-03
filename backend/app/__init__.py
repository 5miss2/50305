from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
bcrypt = Bcrypt()


def create_app(config_name=None):
    app = Flask(__name__)
    
    # 加载配置
    if config_name is None:
        config_name = 'development'
    
    app.config.from_object(f'app.config.{config_name.capitalize()}Config')
    
    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    CORS(app)
    
    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.system import system_bp
    from app.routes.indicator import indicator_bp
    from app.routes.kpi import kpi_bp
    from app.routes.evaluation import evaluation_bp
    from app.routes.result import result_bp
    from app.routes.salary import salary_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(system_bp, url_prefix='/api/system')
    app.register_blueprint(indicator_bp, url_prefix='/api/indicator')
    app.register_blueprint(kpi_bp, url_prefix='/api/kpi')
    app.register_blueprint(evaluation_bp, url_prefix='/api/evaluation')
    app.register_blueprint(result_bp, url_prefix='/api/result')
    app.register_blueprint(salary_bp, url_prefix='/api/salary')
    
    # 健康检查路由
    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'message': '绩效考评系统运行正常'}
    
    return app
