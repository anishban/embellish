import logging
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from extensions import db, migrate
import models  # register every SQLAlchemy model before migration initialization
from routes.auth import auth_bp
from routes.products import products_bp
from routes.orders import orders_bp
from routes.users import users_bp
from routes.owner import owner_bp
def create_app():
    app=Flask(__name__, instance_relative_config=True); app.config.from_object(Config); app.instance_path and __import__('os').makedirs(app.instance_path, exist_ok=True); CORS(app,origins=app.config['CORS_ORIGINS']); db.init_app(app); migrate.init_app(app, db)
    for bp in (auth_bp,products_bp,orders_bp,users_bp,owner_bp): app.register_blueprint(bp,url_prefix='/api')
    @app.get('/api/health')
    def health(): return {'status':'ok','service':'saanvi-api'}
    @app.errorhandler(404)
    def not_found(_): return jsonify(error={'code':'NOT_FOUND','message':'Resource not found.','details':{}}),404
    @app.errorhandler(413)
    def too_large(_): return jsonify(error={'code':'PAYLOAD_TOO_LARGE','message':'Request exceeds the size limit.','details':{}}),413
    @app.errorhandler(Exception)
    def unexpected(exc):
        app.logger.exception('Unhandled request error')
        return jsonify(error={'code':'INTERNAL_ERROR','message':'An unexpected error occurred.','details':{}}),500
    return app
if __name__=='__main__': create_app().run(debug=True)
