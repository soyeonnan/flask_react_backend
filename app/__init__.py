from flask import Flask, jsonify
from .extensions import db, migrate, login_manager, cors
from .config import Config
from .models import User
from flask_login import login_required

def create_app():
  app = Flask(__name__)
  app.config.from_object(Config)


  db.init_app(app)
  migrate.init_app(app, db)
  cors.init_app(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)
  login_manager.init_app(app)

  @login_manager.user_loader # 직접 호출해서 쓰는 함수는 아님 (id만 기억하고 있다가 필요 할 때마다 꺼내서 씀 currentuser 이런 걸 사용함)
  def load_user(user_id):
    return User.query.get(user_id)
  
  @login_manager.unauthorized_handler # 로그인이 필요 한 곳에서 로그인 안 하면 튕기게 함
  def unauthorized():
    return jsonify( { 'ok':False, 'message':'인증 되지 않은 사용자' } ),401
  
  from .blueprints.auth import bp as auth_bp
  from .blueprints.post import bp as post_bp

  app.register_blueprint(auth_bp, url_prefix='/auth')
  app.register_blueprint(post_bp, url_prefix='/post')
  

  @app.route('/check')
  def check():
    return {'ok':True}
  
  @app.route('/check2')
  @login_required # 튕김
  def check2():
    return {'ok':True}
  
  return app