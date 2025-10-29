from flask import Flask
from config import Config
from Models.database import create_tables

def create_app():
    app = Flask(__name__, template_folder='Views')
    app.config.from_object(Config)

    from Controllers.auth_controller import bp as auth_controller
    app.register_blueprint(auth_controller, url_prefix='/auth')

    from Controllers.dashboard_controller import bp as dashboard_controller
    app.register_blueprint(dashboard_controller)

    from Controllers.post_controller import bp as post_controller
    app.register_blueprint(post_controller, url_prefix='/post')

    with app.app_context():
        create_tables()
    
    return app



if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)