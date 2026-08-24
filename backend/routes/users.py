from flask import Blueprint,g,request
from extensions import db
from models import Address,Cart,CartItem,Product
from services.security import error,require_auth
users_bp=Blueprint('users',__name__)
@users_bp.get('/me')
@require_auth()
def me():return g.current_user.to_dict()
@users_bp.patch('/me')
@require_auth()
def update_me():
    data=request.get_json() or {}
    for key in ('first_name','last_name','email_address'):
        if key in data:setattr(g.current_user,key,str(data[key]).strip())
    db.session.commit();return g.current_user.to_dict()
@users_bp.route('/me/addresses',methods=['GET','POST'])
@require_auth()
def addresses():
    if request.method=='GET':return {'addresses':[a.to_dict() for a in g.current_user.addresses]}
    if len(g.current_user.addresses)>=3:return error('ADDRESS_LIMIT','A user may have at most three addresses.')
    data=request.get_json() or {};required=('recipient_name','phone_number','address_line_1','city','state','postal_code')
    if any(not data.get(k) for k in required):return error('VALIDATION_ERROR','Complete address details are required.')
    a=Address(user_id=g.current_user.id,**{k:data.get(k) for k in ('label','recipient_name','phone_number','address_line_1','address_line_2','city','state','postal_code','country','is_default') if data.get(k) is not None});db.session.add(a);db.session.commit();return a.to_dict(),201
@users_bp.route('/me/addresses/<int:id>',methods=['PATCH','DELETE'])
@require_auth()
def address(id):
    a=Address.query.filter_by(id=id,user_id=g.current_user.id).first()
    if not a:return error('NOT_FOUND','Address not found.',404)
    if request.method=='DELETE':db.session.delete(a);db.session.commit();return '',204
    for k in ('label','recipient_name','phone_number','address_line_1','address_line_2','city','state','postal_code','country','is_default'):
        if k in (request.json or {}):setattr(a,k,request.json[k])
    db.session.commit();return a.to_dict()
def cart_data(cart):return {'items':[{'id':i.id,'quantity':i.quantity,'product':i.product.to_dict(),'subtotal':str(i.product.price*i.quantity)} for i in cart.items]}
@users_bp.get('/cart')
@require_auth()
def cart():
    cart=g.current_user.cart or Cart(user_id=g.current_user.id);db.session.add(cart);db.session.commit();return cart_data(cart)
@users_bp.post('/cart/items')
@require_auth()
def add_cart():
    data=request.get_json() or {};product=db.session.get(Product,data.get('product_id'));quantity=int(data.get('quantity',0))
    if not product or product.availability!='available':return error('PRODUCT_UNAVAILABLE','Product is unavailable.',422)
    if quantity<1 or quantity>product.inventory_quantity:return error('INVALID_QUANTITY','Requested quantity is unavailable.',422)
    cart=g.current_user.cart or Cart(user_id=g.current_user.id);item=next((x for x in cart.items if x.product_id==product.id),None)
    if item:item.quantity+=quantity
    else:cart.items.append(CartItem(product_id=product.id,quantity=quantity))
    if item and item.quantity>product.inventory_quantity:return error('INVALID_QUANTITY','Requested quantity is unavailable.',422)
    db.session.add(cart);db.session.commit();return cart_data(cart),201
@users_bp.patch('/cart/items/<int:id>')
@require_auth()
def change_cart(id):
    item=CartItem.query.join(Cart).filter(Cart.user_id==g.current_user.id,CartItem.id==id).first()
    quantity=int((request.get_json() or {}).get('quantity',0))
    if not item:return error('NOT_FOUND','Cart item not found.',404)
    if quantity<1 or quantity>item.product.inventory_quantity:return error('INVALID_QUANTITY','Requested quantity is unavailable.',422)
    item.quantity=quantity;db.session.commit();return cart_data(item.cart)
@users_bp.delete('/cart/items/<int:id>')
@require_auth()
def remove_cart(id):
    item=CartItem.query.join(Cart).filter(Cart.user_id==g.current_user.id,CartItem.id==id).first()
    if not item:return error('NOT_FOUND','Cart item not found.',404)
    db.session.delete(item);db.session.commit();return '',204
@users_bp.delete('/cart')
@require_auth()
def clear_cart():
    if g.current_user.cart:g.current_user.cart.items.clear();db.session.commit()
    return '',204
