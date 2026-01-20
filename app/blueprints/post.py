from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ..models import Post
from ..extensions import db

bp = Blueprint('post',__name__)

@bp.post('')
@login_required
def create_post():
  data = request.get_json()

  title = data.get('title')
  content = data.get('content')

  if not title or not content:
    return jsonify({'ok':False, 'message':'제목,내용은 필수 입력'}),400
  
  post = Post(title=title, content=content, author_id=current_user.id)

  db.session.add(post)
  db.session.commit()

  return jsonify({'ok':True, 'message':'글 등록 완료' }), 200

@bp.get('')
def post_list():
  posts = db.session.query(Post).order_by(Post.created_at.desc()).all() # 이건 리스트임

  return jsonify({'ok':True, 'posts':[ post.to_dict() for post in posts ]})

@bp.get('/<post_id>')
def detail(post_id):
  # post = Post.query.get_or_404(post_id) -> 내가 쓴 건데 오류남
  post = db.session.query(Post).get(post_id)

  return jsonify({'ok':True, 'post':post.to_dict()})



