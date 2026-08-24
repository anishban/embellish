from flask import Blueprint,request
from extensions import db
from models import Receipt,User
from services.order_service import create_receipt
orders_bp=Blueprint('orders',__name__)
@orders_bp.post('/receipts')
def receipt_create():
    try:return create_receipt(request.get_json() or {}).to_dict(),201
    except ValueError as e:db.session.rollback();return {'error':str(e)},400
@orders_bp.get('/receipts/<int:id>')
def receipt(id):return db.get_or_404(Receipt,id).to_dict()
@orders_bp.get('/users/<int:id>/receipts')
def receipts_for_user(id):return {'receipts':[x.to_dict() for x in Receipt.query.filter_by(user_id=id).all()]}
