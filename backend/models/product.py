from datetime import datetime
from extensions import db
class Product(db.Model):
    __tablename__='products'; id=db.Column(db.Integer,primary_key=True); type=db.Column(db.String(80),nullable=False,default='Saree'); name=db.Column(db.String(160),nullable=False); slug=db.Column(db.String(180),unique=True); sku=db.Column(db.String(80),unique=True); fabric=db.Column(db.String(120)); category_id=db.Column(db.Integer,db.ForeignKey('categories.id')); featured=db.Column(db.Boolean,default=False,nullable=False); description=db.Column(db.Text); price=db.Column(db.Numeric(12,2),nullable=False); added_on=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); availability=db.Column(db.String(30),nullable=False,default='available'); inventory_quantity=db.Column(db.Integer,nullable=False,default=0); sold_on=db.Column(db.DateTime); sold_to=db.Column(db.Integer,db.ForeignKey('users.id')); receipt_id=db.Column(db.Integer,db.ForeignKey('receipts.id')); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); updated_at=db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)
    photos=db.relationship('ProductPhoto',back_populates='product',cascade='all, delete-orphan',order_by='ProductPhoto.display_order'); receipt_items=db.relationship('ReceiptItem',back_populates='product')
    category=db.relationship('Category',back_populates='products')
    def to_dict(self):
        from models.discount import Discount
        price=self.price;applied=[]
        from datetime import datetime
        for discount in Discount.query.filter_by(active=True).all():
            if (discount.starts_at and discount.starts_at>datetime.utcnow()) or (discount.ends_at and discount.ends_at<datetime.utcnow()):continue
            targets=(discount.target or '').split(',');matches=discount.scope=='all' or (discount.scope=='type' and discount.target==self.type) or (discount.scope=='product' and str(self.id) in targets) or (discount.scope=='group' and str(self.id) in targets)
            if matches: price=max(0,price*(1-discount.value/100) if discount.kind=='percent' else price-discount.value);applied.append(discount.id)
        return {'id':self.id,'name':self.name,'slug':self.slug,'sku':self.sku,'description':self.description,'price':str(price),'original_price':str(self.price),'discount_ids':applied,'fabric':self.fabric,'saree_type':self.type,'category':self.category.to_dict() if self.category else None,'availability':self.availability,'stock_quantity':self.inventory_quantity,'featured':self.featured,'images':[p.to_dict() for p in self.photos]}
class ProductPhoto(db.Model):
    __tablename__='product_photos'; id=db.Column(db.Integer,primary_key=True); product_id=db.Column(db.Integer,db.ForeignKey('products.id'),nullable=False,index=True); photo_url=db.Column(db.String(500),nullable=False); display_order=db.Column(db.Integer,nullable=False,default=0); is_primary=db.Column(db.Boolean,nullable=False,default=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False); product=db.relationship('Product',back_populates='photos')
    def to_dict(self): return {'id':self.id,'url':self.photo_url,'display_order':self.display_order,'is_primary':self.is_primary}
