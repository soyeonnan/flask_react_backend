from datetime import datetime
from ..extensions import db

class Post(db.Model):
  __tablename__ = 'posts'

  id = db.Column(db.Integer, primary_key=True)
  title = db.Column(db.String(255), nullable=False)
  content = db.Column(db.Text(), nullable=False)
  author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
  author = db.relationship('User',backref=db.backref('posts'))
  created_at = db.Column(db.DateTime, default=datetime.now)
  
  def to_dict(self): # 정보들을 딕셔너리로 변환해주는 함수 (게시물 가져 올 때 json으로 변환이 안 되서)
    return {
      'id':self.id,
      'title':self.title,
      'content':self.content,
      'created_at':self.created_at,
      'author':{ 
        'id':self.author_id,
        'nickname':self.author.nickname # User가 아니라 author를 통해 정보를 가져 옴
      }
    }