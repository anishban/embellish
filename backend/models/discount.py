from datetime import datetime
from extensions import db
class Discount(db.Model):
    __tablename__='discounts'; id=db.Column(db.Integer,primary_key=True); scope=db.Column(db.String(20),nullable=False); target=db.Column(db.Text); kind=db.Column(db.String(12),nullable=False); value=db.Column(db.Numeric(12,2),nullable=False); starts_at=db.Column(db.DateTime); ends_at=db.Column(db.DateTime); active=db.Column(db.Boolean,default=True,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False)
