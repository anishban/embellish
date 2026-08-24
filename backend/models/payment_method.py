from datetime import datetime
from extensions import db
class PaymentMethod(db.Model):
    __tablename__='payment_methods'; id=db.Column(db.Integer,primary_key=True); user_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False); type=db.Column(db.String(20),nullable=False); provider=db.Column(db.String(50)); display_name=db.Column(db.String(100)); last_four=db.Column(db.String(4)); external_token=db.Column(db.String(255)); is_default=db.Column(db.Boolean,default=False,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); user=db.relationship('User',back_populates='payment_methods')
