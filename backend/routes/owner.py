from flask import Blueprint,request
from datetime import datetime
from pathlib import Path
from werkzeug.utils import secure_filename
from sqlalchemy import func
from extensions import db
from models import Receipt,Product,ProductPhoto,Complaint,User,Discount
from services.order_service import set_status
from services.security import error,require_auth
owner_bp=Blueprint('owner',__name__)
@owner_bp.get('/owner/dashboard')
@require_auth(owner=True)
def dashboard():
    receipts=Receipt.query.all();return {'total_orders':len(receipts),'pending_orders':sum(x.order_status=='pending' for x in receipts),'completed_orders':sum(x.order_status=='delivered' for x in receipts),'total_revenue':str(sum((x.total for x in receipts if x.order_status!='cancelled'),start=0)),'products':Product.query.count(),'low_stock':Product.query.filter(Product.inventory_quantity<=3).count(),'complaints':Complaint.query.filter(Complaint.status!='resolved').count()}
@owner_bp.get('/owner/inventory')
@require_auth(owner=True)
def inventory():return {'products':[p.to_dict() for p in Product.query.order_by(Product.name).all()]}
@owner_bp.patch('/owner/inventory/<int:id>')
@require_auth(owner=True)
def update_inventory(id):
    product=db.get_or_404(Product,id);data=request.get_json(silent=True) or request.form.to_dict()
    try:quantity=int(data.get('inventory_quantity',product.inventory_quantity))
    except (KeyError,ValueError,TypeError):return error('VALIDATION_ERROR','A valid inventory quantity is required.')
    if quantity<0:return error('VALIDATION_ERROR','Inventory cannot be negative.')
    for key in ('name','type'):
        if data.get(key):setattr(product,key,data[key].strip())
    if data.get('price') is not None:product.price=float(data['price'])
    photo=request.files.get('photo')
    if photo and photo.filename:
        if Path(photo.filename).suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:return error('VALIDATION_ERROR','Upload a JPG, PNG, or WebP image.')
        filename=secure_filename(photo.filename);photo.save(Path(request.root_path)/'static'/'products'/filename)
        product.photos.clear();product.photos.append(ProductPhoto(photo_url=f'/static/products/{filename}',display_order=0,is_primary=True))
    product.inventory_quantity=quantity;product.availability=data.get('availability','available' if quantity else 'out_of_stock');db.session.commit();return product.to_dict()
@owner_bp.get('/owner/sales')
@require_auth(owner=True)
def sales():
    return {'sales':[dict(receipt.to_dict(),customer=receipt.user.to_dict()) for receipt in Receipt.query.order_by(Receipt.placed_at.desc()).all()]}
@owner_bp.get('/owner/receipts/<int:id>')
@require_auth(owner=True)
def receipt(id):return db.get_or_404(Receipt,id).to_dict()
@owner_bp.patch('/owner/receipts/<int:id>/status')
@require_auth(owner=True)
def receipt_status(id):
    try:return set_status(db.get_or_404(Receipt,id),(request.get_json() or {}).get('status')).to_dict()
    except ValueError as e:return error('INVALID_STATUS',str(e),422)
@owner_bp.get('/owner/complaints')
@require_auth(owner=True)
def complaints():return {'complaints':[{'id':x.id,'customer_id':x.user_id,'receipt_id':x.receipt_id,'subject':x.subject,'description':x.description,'status':x.status,'created_at':x.created_at.isoformat()} for x in Complaint.query.order_by(Complaint.created_at.desc()).all()]}
@owner_bp.patch('/owner/complaints/<int:id>')
@require_auth(owner=True)
def complaint(id):
    item=db.get_or_404(Complaint,id);data=request.get_json() or {};status=data.get('status',item.status)
    if status not in {'pending','investigating','resolved'}:return error('VALIDATION_ERROR','Invalid complaint status.')
    item.status=status;item.owner_response=data.get('owner_response',item.owner_response);db.session.commit();return {'id':item.id,'status':item.status}
@owner_bp.route('/owner/discounts',methods=['GET','POST'])
@require_auth(owner=True)
def discounts():
    if request.method=='GET':return {'discounts':[{'id':d.id,'scope':d.scope,'target':d.target,'kind':d.kind,'value':str(d.value),'active':d.active,'starts_at':d.starts_at.isoformat() if d.starts_at else None,'ends_at':d.ends_at.isoformat() if d.ends_at else None} for d in Discount.query.order_by(Discount.created_at.desc()).all()]}
    data=request.get_json() or {}
    if data.get('scope') not in {'all','type','group','product'} or data.get('kind') not in {'percent','flat'}:return error('VALIDATION_ERROR','Choose a valid discount scope and kind.')
    try:value=float(data.get('value',0))
    except ValueError:return error('VALIDATION_ERROR','Discount value must be numeric.')
    if value<=0:return error('VALIDATION_ERROR','Discount value must be positive.')
    parse=lambda x:datetime.fromisoformat(x) if x else None
    try:d=Discount(scope=data['scope'],target=data.get('target',''),kind=data['kind'],value=value,starts_at=parse(data.get('starts_at')),ends_at=parse(data.get('ends_at')))
    except ValueError:return error('VALIDATION_ERROR','Invalid schedule date.')
    db.session.add(d);db.session.commit();return {'id':d.id},201
@owner_bp.delete('/owner/discounts/<int:id>')
@require_auth(owner=True)
def delete_discount(id):
    db.session.delete(db.get_or_404(Discount,id));db.session.commit();return '',204
