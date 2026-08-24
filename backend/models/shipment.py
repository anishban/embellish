from datetime import datetime
from extensions import db
class Shipment(db.Model):
    __tablename__='shipments'; id=db.Column(db.Integer,primary_key=True); receipt_id=db.Column(db.Integer,db.ForeignKey('receipts.id'),unique=True,nullable=False); tracking_number=db.Column(db.String(80),unique=True); carrier=db.Column(db.String(80)); status=db.Column(db.String(30),nullable=False,default='pending'); shipped_at=db.Column(db.DateTime); delivered_at=db.Column(db.DateTime); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); updated_at=db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False); receipt=db.relationship('Receipt',back_populates='shipment')
