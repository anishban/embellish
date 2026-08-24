from decimal import Decimal, InvalidOperation
from pathlib import Path
from flask import Blueprint,request
from werkzeug.utils import secure_filename
from extensions import db
from models import Product, ProductPhoto
from services.security import require_auth
products_bp=Blueprint('products',__name__)
@products_bp.get('/products')
def list_products(): return {'products':[p.to_dict() for p in Product.query.order_by(Product.id).all()]}
@products_bp.get('/products/<int:id>')
def product(id):
    p=db.get_or_404(Product,id); return p.to_dict()
@products_bp.post('/products')
@require_auth(owner=True)
def create_product():
    data=request.get_json(silent=True) or request.form.to_dict()
    try: price=Decimal(str(data['price']))
    except (KeyError,InvalidOperation): return {'error':'A valid price is required.'},400
    if price<0 or int(data.get('inventory_quantity',0))<0:return {'error':'Price and inventory cannot be negative.'},400
    if not data.get('name') or not data.get('type'):return {'error':{'code':'VALIDATION_ERROR','message':'Type and name are required.','details':{}}},400
    quantity=int(data.get('inventory_quantity',0));p=Product(name=data['name'].strip(),description=data.get('description','').strip(),type=data['type'].strip(),price=price,inventory_quantity=quantity,availability='available' if quantity else 'out_of_stock')
    photo=request.files.get('photo');urls=data.get('photos',[])
    if photo and photo.filename:
        if Path(photo.filename).suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:return {'error':{'code':'VALIDATION_ERROR','message':'Upload a JPG, PNG, or WebP image.','details':{}}},400
        filename=secure_filename(photo.filename);destination=Path(request.root_path)/'static'/'products'/filename;photo.save(destination);urls=[f'/static/products/{filename}']
    p.photos=[ProductPhoto(photo_url=url,display_order=i,is_primary=i==0) for i,url in enumerate(urls if isinstance(urls,list) else [urls])];db.session.add(p);db.session.commit();return p.to_dict(),201
@products_bp.put('/products/<int:id>')
@require_auth(owner=True)
def update_product(id):
    p=db.get_or_404(Product,id);data=request.get_json() or {}
    for key in ('name','description','type','availability'):
        if key in data:setattr(p,key,data[key])
    if 'price' in data:
        p.price=Decimal(str(data['price']))
        if p.price<0:return {'error':'Price cannot be negative.'},400
    if 'inventory_quantity' in data:
        p.inventory_quantity=int(data['inventory_quantity'])
        if p.inventory_quantity<0:return {'error':'Inventory cannot be negative.'},400
    db.session.commit();return p.to_dict()
@products_bp.delete('/products/<int:id>')
@require_auth(owner=True)
def deactivate_product(id):
    p=db.get_or_404(Product,id);p.availability='inactive';db.session.commit();return {'id':id,'availability':'inactive'}
