import os
from pathlib import Path
from flask import Flask
from extensions import db, login_manager
from models import User
from dotenv import load_dotenv

load_dotenv()

def create_app():
    project_root = Path(__file__).resolve().parent
    instance_path = project_root / 'instance'
    instance_path.mkdir(parents=True, exist_ok=True)

    app = Flask(__name__, instance_path=str(instance_path), instance_relative_config=True)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    database_url = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'

    if database_url.startswith('sqlite:///') and not database_url.startswith('sqlite:////'):
        sqlite_rel_path = database_url.replace('sqlite:///', '', 1)
        sqlite_abs_path = (instance_path / sqlite_rel_path).resolve()
        database_url = f"sqlite:///{sqlite_abs_path.as_posix()}"

    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)

    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from routes import auth, tasks
    app.register_blueprint(auth)
    app.register_blueprint(tasks)

    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == '__main__':
    app.run(port=5001, debug=os.environ.get('FLASK_ENV') == 'development')
