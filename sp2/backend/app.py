"""SurakshaPay Phase 2 – Flask Application"""
from flask import Flask, render_template, jsonify
try:
    from flask_cors import CORS
except ImportError:
    class CORS:
        def __init__(self, *a, **kw): pass
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from database import init_db
from routes.auth import auth_bp
from routes.policy import policy_bp
from routes.claims import claims_bp
from routes.dashboard import dashboard_bp
from routes.triggers import triggers_bp
from routes.admin import admin_bp

def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'templates'),
        static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static'),
    )
    app.config['SECRET_KEY'] = 'surakshapay-phase2-2024'
    app.config['DATABASE']   = os.path.join(os.path.dirname(__file__), '..', 'data', 'surakshapay.db')
    CORS(app)
    init_db(app)
    app.register_blueprint(auth_bp,      url_prefix='/api/auth')
    app.register_blueprint(policy_bp,    url_prefix='/api/policy')
    app.register_blueprint(claims_bp,    url_prefix='/api/claims')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(triggers_bp,  url_prefix='/api/triggers')
    app.register_blueprint(admin_bp,     url_prefix='/api/admin')

    @app.route('/')
    def index(): return render_template('index.html')
    @app.route('/dashboard')
    def dashboard(): return render_template('dashboard.html')
    @app.route('/admin')
    def admin_page(): return render_template('admin.html')
    @app.errorhandler(404)
    def not_found(e): return jsonify({'error': 'Not found'}), 404
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
