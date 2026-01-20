from flask import Blueprint, request, jsonify
from email_validator import validate_email, EmailNotValidError
from .. extensions import db
from ..models import User
from flask_login import login_user, login_required, current_user, logout_user

bp = Blueprint('auth', __name__)

@bp.post('/signup')
def signup():
  data = request.get_json()

  username = data.get('username')   # print("=============") -> 확인용
  password = data.get('password')   # print(type(data))
  email = data.get('email')         # print(data)
  nickname = data.get('nickname')   # return ""

  if not username or not password or not email:
    return jsonify({'ok':False, 'message':'아이디,비번,이메일은 필수 입력 바람'}), 400
  
  try:
    validate_email(email) # 유효성 검사를 함 -> 이메일 형식이 아니면 예외 발생
  except EmailNotValidError as e : # 함수명이 넘 길어서 별칭을 e로 달음
    return jsonify({'ok':False, 'message':str(e)}), 400 
  except Exception:
    return jsonify({'ok':False, 'message': '알 수 없는 이유로 인해 오류 발생'}) # 또 다른 예외가 발생되면 여기서 걸르게 최종적으로 Exception 구현까지 해주면 좋음

  user = User(username=username, email=email, nickname=nickname) # 비번은 암호화가 필요해서 넣지 않음
  user.set_password(password)
  
  db.session.add(user)
  
  try:
    db.session.commit()
  except Exception:
    db.session.rollback()
    return jsonify({'ok':False, 'message':'이미 등록 된 아이디, 이메일 임'}), 400
  
  return jsonify({'ok':True, 'message':'회원 가입 완료', 'user':user.to_dict()}),200 # 유저 자체가 json으로 형변환이 불가능해서 user.py에 딕셔너리 형태로 봐꾸는 함수를 만든 걸 호출함
 
@bp.post('/login')
def login():

  data = request.get_json()

  username = data.get('username')
  password = data.get('password')

  if not username or not password:
    return jsonify({'ok':False, 'message':'아이디 비번 입력 바람'})

  # 사용자가 입력한 username에 해당하는 레코드를 DB에서 꺼내옴
  user = db.session.query(User).filter(User.username == username).first() # all은 리스트 형태로 있어서 모든 게 꺼내와짐

  # 꺼내왔는데 없을 수 있고 -> username이 잘못 입력 됐을수도 있음
  # 있으면 -> 이번 검사
  if not user or not user.check_password(password):
    return jsonify({'ok':False, 'message':'아이디 또는 비번 틀림'}), 400
  
  login_user(user)
  return jsonify({'ok':True, 'message':'로그인 성공','user':user.to_dict() })
  # 프론트에서 아이디 비번을 받음
  # 아이디 비번을 검사
  # 아이디,비번이 일치하면 로그인 처리를 해줌
  # 중간 중간 문제 있을 때 응답, 성공 시 응답 처리
  
  # == 응답 == 
  # 실패 시 전부 ok : False, 성공 시 ok : True
  # 아이디, 비번이 안 왔으면 message : 아이디 비번 입력바람
  # 아이디, 이번이 일치하지 않으면 : 잘못 된 정보입니다.
  # 로그인 성공 : 로그인 성공, 로그인 성공한 유저 객체

@bp.get('/me') # 새로고침을 하면 초기화되서 로그인 한 쿠키가 사라짐 그래서 인증자 정보를 보내줌?
def me():
  if current_user.is_authenticated: # is_authenticated -> 로그인 상황을 True,False로 나타내줌
    return jsonify({'ok':True, 'user':current_user.to_dict() }),200
  return jsonify({'ok':False, 'user': None}),200

@bp.post('/logout')
@login_required
def logout():
  logout_user()
  return jsonify({'ok':True, 'message':'로그아웃 성공'}), 200