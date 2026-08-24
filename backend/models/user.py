from datetime import datetime
from extensions import db
class User(db.Model):
    __tablename__='users'
    id=db.Column(db.Integer,primary_key=True); username=db.Column(db.String(80),unique=True,nullable=False,index=True)
    first_name=db.Column(db.String(80),nullable=False); last_name=db.Column(db.String(80),nullable=False)
    phone_number=db.Column(db.String(20),unique=True,nullable=False,index=True); email_address=db.Column(db.String(120),unique=True,nullable=False,index=True)
    role=db.Column(db.String(20),nullable=False,default='customer'); password_hash=db.Column(db.String(255)); phone_verified=db.Column(db.Boolean,nullable=False,default=True); is_active=db.Column(db.Boolean,nullable=False,default=True); last_login_at=db.Column(db.DateTime)
    created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); updated_at=db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)
    addresses=db.relationship('Address',back_populates='user',cascade='all, delete-orphan'); receipts=db.relationship('Receipt',back_populates='user'); wishlist_items=db.relationship('WishlistItem',back_populates='user',cascade='all, delete-orphan'); payment_methods=db.relationship('PaymentMethod',back_populates='user',cascade='all, delete-orphan'); cart=db.relationship('Cart',back_populates='user',uselist=False,cascade='all, delete-orphan')
    def to_dict(self): return {'id':self.id,'name':f'{self.first_name} {self.last_name}'.strip(),'username':self.username,'phone_number':self.phone_number,'email_address':self.email_address,'role':self.role,'phone_verified':self.phone_verified,'is_active':self.is_active}
