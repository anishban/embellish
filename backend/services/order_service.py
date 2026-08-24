from datetime import datetime
from decimal import Decimal
from extensions import db
from models import Receipt, ReceiptItem, Product
def create_receipt(data):
    items=data.get('items',[])
    if not items: raise ValueError('An order must contain at least one item.')
    user_id=data.get('user_id'); shipping_address_id=data.get('shipping_address_id')
    if not user_id or not shipping_address_id: raise ValueError('User and shipping address are required.')
    subtotal=Decimal('0')
    resolved=[]
    for line in items:
        product=db.get_or_404(Product,line.get('product_id'));quantity=int(line.get('quantity',0))
        if quantity < 1 or product.inventory_quantity < quantity or product.availability!='available': raise ValueError(f'Insufficient inventory for {product.name}.')
        line_total=product.price*quantity;subtotal+=line_total;resolved.append((product,quantity,line_total))
    shipping=Decimal(str(data.get('shipping_cost',0)));tax=Decimal(str(data.get('tax',0)));discount=Decimal(str(data.get('discount',0)));total=subtotal+shipping+tax-discount
    if total<0: raise ValueError('Order total cannot be negative.')
    number=f"REC-{datetime.utcnow():%Y}-{Receipt.query.count()+1:06d}"
    receipt=Receipt(receipt_number=number,user_id=user_id,billing_address_id=data.get('billing_address_id') or shipping_address_id,shipping_address_id=shipping_address_id,subtotal=subtotal,shipping_cost=shipping,tax=tax,discount=discount,total=total,payment_method='cash_on_delivery')
    for product,quantity,line_total in resolved: receipt.items.append(ReceiptItem(product_id=product.id,product_name=product.name,quantity=quantity,unit_price=product.price,subtotal=line_total))
    db.session.add(receipt);db.session.commit();return receipt
def set_status(receipt,status):
    valid={'pending','accepted','rejected','processing','shipped','delivered','cancelled'}
    if status not in valid: raise ValueError('Invalid order status.')
    if status=='accepted' and receipt.order_status=='pending':
        for item in receipt.items:
            if item.product.inventory_quantity<item.quantity: raise ValueError(f'Insufficient inventory for {item.product_name}.')
            item.product.inventory_quantity-=item.quantity
            if item.product.inventory_quantity==0:item.product.availability='out_of_stock'
        receipt.accepted_at=datetime.utcnow()
    if status in {'rejected','cancelled'} and receipt.order_status in {'accepted','processing','shipped'}:
        for item in receipt.items:item.product.inventory_quantity+=item.quantity;item.product.availability='available'
        receipt.cancelled_at=datetime.utcnow()
    if status=='shipped':receipt.shipped_at=datetime.utcnow()
    if status=='delivered':receipt.delivered_at=datetime.utcnow();receipt.payment_status='paid'
    receipt.order_status=status;db.session.commit();return receipt
