from extensions import db
class ReceiptItem(db.Model):
    __tablename__='receipt_items'; id=db.Column(db.Integer,primary_key=True); receipt_id=db.Column(db.Integer,db.ForeignKey('receipts.id'),nullable=False,index=True); product_id=db.Column(db.Integer,db.ForeignKey('products.id'),nullable=False); product_name=db.Column(db.String(160),nullable=False); quantity=db.Column(db.Integer,nullable=False); unit_price=db.Column(db.Numeric(12,2),nullable=False); subtotal=db.Column(db.Numeric(12,2),nullable=False)
    receipt=db.relationship('Receipt',back_populates='items'); product=db.relationship('Product',back_populates='receipt_items')
    def to_dict(self): return {'id':self.id,'product_id':self.product_id,'product_name':self.product_name,'quantity':self.quantity,'unit_price':str(self.unit_price),'subtotal':str(self.subtotal)}
