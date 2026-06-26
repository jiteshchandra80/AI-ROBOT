import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

def create_app(config_class='config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extension objects
    db.init_app(app)
    login_manager.init_app(app)
    
    # Ensure Upload and Instance folders exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, '..', 'instance'), exist_ok=True)
    
    # User loader callback for Flask-Login
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.resume import resume_bp
    from app.routes.interview import interview_bp
    from app.routes.coding import coding_bp
    from app.routes.generators import generators_bp
    from app.routes.chat import chat_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(resume_bp, url_prefix='/resume')
    app.register_blueprint(interview_bp, url_prefix='/interview')
    app.register_blueprint(coding_bp, url_prefix='/coding')
    app.register_blueprint(generators_bp, url_prefix='/generators')
    app.register_blueprint(chat_bp, url_prefix='/chat')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Inject global variables/functions for templates
    @app.context_processor
    def inject_now():
        import datetime
        import json
        return {
            'now': datetime.datetime.utcnow(),
            'json_loads': json.loads,
            'json_dumps': json.dumps
        }
        
    return app
