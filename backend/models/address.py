from datetime import datetime
from extensions import db
class Address(db.Model):
    __tablename__='addresses'; id=db.Column(db.Integer,primary_key=True); user_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False,index=True)
    label=db.Column(db.String(20),nullable=False,default='Home'); recipient_name=db.Column(db.String(160),nullable=False); phone_number=db.Column(db.String(20),nullable=False); address_line_1=db.Column(db.String(200),nullable=False); address_line_2=db.Column(db.String(200)); city=db.Column(db.String(80),nullable=False); state=db.Column(db.String(80),nullable=False); postal_code=db.Column(db.String(20),nullable=False); country=db.Column(db.String(80),nullable=False,default='India'); is_default=db.Column(db.Boolean,nullable=False,default=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); updated_at=db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)
    user=db.relationship('User',back_populates='addresses')
    def to_dict(self): return {k:getattr(self,k) for k in ('id','user_id','label','recipient_name','phone_number','address_line_1','address_line_2','city','state','postal_code','country','is_default')}
