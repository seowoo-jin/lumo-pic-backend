import os
import logging
from flask import Flask
from flask_cors import CORS
from flask_restx import Api

from config import Config
from app.extensions import db, migrate, bcrypt, limiter

logger = logging.getLogger(__name__)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Test if configured DB is reachable; fall back to SQLite if not
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    if db_uri.startswith('mysql') or db_uri.startswith('postgresql'):
        try:
            from sqlalchemy import create_engine
            engine = create_engine(db_uri, pool_pre_ping=True)
            conn = engine.connect()
            conn.close()
            engine.dispose()
        except Exception as e:
            logger.warning(f'Could not connect to database ({e}). Falling back to SQLite.')
            app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pickpic.db'
            app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {}

    # If using SQLite, remove pool options that don't apply
    if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite'):
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {}

    # Ensure upload folder exists
    upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    limiter.init_app(app)
    cors_origins = os.getenv('CORS_ORIGINS', '*')
    if cors_origins != '*':
        cors_origins = [o.strip() for o in cors_origins.split(',')]
    CORS(app, resources={r"/api/*": {"origins": cors_origins}})

    # Serve uploaded files statically in development
    from flask import send_from_directory

    @app.route('/uploads/<path:filename>')
    def serve_upload(filename):
        return send_from_directory(
            os.path.abspath(upload_folder), filename
        )

    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'ok'}, 200

    # Create API
    authorizations = {
        'Bearer': {
            'type': 'apiKey',
            'in': 'header',
            'name': 'Authorization',
            'description': 'JWT Bearer token. Format: "Bearer {token}"'
        }
    }
    api = Api(
        app,
        version='1.0',
        title='PickPic API',
        description='PickPic Photo Gallery Community API',
        doc='/docs',
        authorizations=authorizations,
        security='Bearer',
    )

    # Register namespaces
    from app.auth.controller import ns as auth_ns
    from app.user.controller import ns as user_ns
    from app.community.controller import ns as community_ns
    from app.comment.controller import ns as comment_ns
    from app.battle.controller import ns as battle_ns
    from app.admin.controller import ns as admin_ns

    api.add_namespace(auth_ns, path='/api/v1/auth')
    api.add_namespace(user_ns, path='/api/v1/users')
    api.add_namespace(community_ns, path='/api/v1/posts')
    api.add_namespace(comment_ns, path='/api/v1/posts')
    api.add_namespace(battle_ns, path='/api/v1/battle')
    api.add_namespace(admin_ns, path='/api/v1/admin')

    # Create tables
    with app.app_context():
        from app.infra_model import user_model, post_model, comment_model
        from app.infra_model import battle_vote_model, weekly_winner_model, admin_log_model
        db.create_all()

    return app
