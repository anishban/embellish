from datetime import datetime
from flask import Blueprint,request
from werkzeug.security import check_password_hash,generate_password_hash
from extensions import db
from models import User
from services.security import error,normalize_phone,token_for
auth_bp=Blueprint('auth',__name__)
def split_name(value):
    parts=(value or '').strip().split(maxsplit=1);return (parts[0],parts[1] if len(parts)>1 else '') if parts else (None,None)
def validate_password(value):
    if not isinstance(value,str) or len(value)<8:return 'Password must contain at least 8 characters.'
    if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):return 'Password must include a letter and a number.'
    return None
@auth_bp.post('/auth/signup')
def signup():
    data=request.get_json() or {};first,last=split_name(data.get('name'));password=data.get('password');message=validate_password(password)
    if not first:return error('VALIDATION_ERROR','Name is required.')
    if message:return error('VALIDATION_ERROR',message)
    try:phone=normalize_phone(data.get('phone_number') or data.get('phone'))
    except ValueError as e:return error('VALIDATION_ERROR',str(e))
    if User.query.filter_by(phone_number=phone).first():return error('CONFLICT','An account already exists for this phone number.',409)
    username=f'user_{phone[-10:]}';email=data.get('email') or f'{username}@local.invalid'
    if User.query.filter_by(email_address=email).first():return error('CONFLICT','An account already exists for this email address.',409)
    user=User(username=username,first_name=first,last_name=last,phone_number=phone,email_address=email,password_hash=generate_password_hash(password),phone_verified=True);db.session.add(user);db.session.commit();return {'token':token_for(user),'user':user.to_dict()},201
@auth_bp.post('/auth/login')
def login():
    data=request.get_json() or {}
    try:phone=normalize_phone(data.get('phone_number') or data.get('phone'))
    except ValueError as e:return error('VALIDATION_ERROR',str(e))
    user=User.query.filter_by(phone_number=phone).first()
    if not user or not user.password_hash or not check_password_hash(user.password_hash,data.get('password','')):return error('INVALID_CREDENTIALS','Invalid phone number or password.',401)
    if not user.is_active:return error('ACCOUNT_DISABLED','This account is unavailable.',403)
    user.last_login_at=datetime.utcnow();db.session.commit();return {'token':token_for(user),'user':user.to_dict()}
@auth_bp.post('/auth/logout')
def logout():return '',204
