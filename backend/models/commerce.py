from datetime import datetime
from extensions import db
class Category(db.Model):
    __tablename__='categories'; id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(100),unique=True,nullable=False); slug=db.Column(db.String(120),unique=True,nullable=False); description=db.Column(db.Text); active=db.Column(db.Boolean,default=True,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); updated_at=db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False); products=db.relationship('Product',back_populates='category')
    def to_dict(self): return {'id':self.id,'name':self.name,'slug':self.slug,'description':self.description}
class OtpCode(db.Model):
    __tablename__='otp_codes'; id=db.Column(db.Integer,primary_key=True); phone_number=db.Column(db.String(20),nullable=False,index=True); code_hash=db.Column(db.String(255),nullable=False); purpose=db.Column(db.String(30),nullable=False); expires_at=db.Column(db.DateTime,nullable=False); attempts=db.Column(db.Integer,default=0,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); consumed_at=db.Column(db.DateTime); request_ip=db.Column(db.String(64))
class Cart(db.Model):
    __tablename__='carts'; id=db.Column(db.Integer,primary_key=True); user_id=db.Column(db.Integer,db.ForeignKey('users.id'),unique=True,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); updated_at=db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False); user=db.relationship('User',back_populates='cart'); items=db.relationship('CartItem',back_populates='cart',cascade='all, delete-orphan')
class CartItem(db.Model):
    __tablename__='cart_items'; __table_args__=(db.UniqueConstraint('cart_id','product_id',name='uq_cart_product'),); id=db.Column(db.Integer,primary_key=True); cart_id=db.Column(db.Integer,db.ForeignKey('carts.id'),nullable=False); product_id=db.Column(db.Integer,db.ForeignKey('products.id'),nullable=False); quantity=db.Column(db.Integer,nullable=False); cart=db.relationship('Cart',back_populates='items'); product=db.relationship('Product')
