import re
from functools import wraps
from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from extensions import db
from models import User
def error(code,message,status=400,details=None): return {'error':{'code':code,'message':message,'details':details or {}}},status
def normalize_phone(value):
    digits=re.sub(r'\D','',str(value or ''))
    if len(digits)==10:return '+91'+digits
    if 10<=len(digits)<=15 and str(value).strip().startswith('+'):return '+'+digits
    raise ValueError('Enter a valid phone number.')
def token_for(user):return URLSafeTimedSerializer(current_app.config['SECRET_KEY']).dumps({'id':user.id},salt='auth-token')
def require_auth(owner=False):
    def deco(fn):
        @wraps(fn)
        def wrapped(*args,**kwargs):
            token=request.headers.get('Authorization','').removeprefix('Bearer ').strip()
            if not token:return error('UNAUTHENTICATED','Authentication is required.',401)
            try:payload=URLSafeTimedSerializer(current_app.config['SECRET_KEY']).loads(token,salt='auth-token',max_age=604800)
            except (BadSignature,SignatureExpired):return error('UNAUTHENTICATED','Invalid or expired token.',401)
            g.current_user=db.session.get(User,payload.get('id'))
            if not g.current_user or not g.current_user.is_active:return error('UNAUTHENTICATED','Account is unavailable.',401)
            if owner and g.current_user.role!='owner':return error('FORBIDDEN','Owner access is required.',403)
            return fn(*args,**kwargs)
        return wrapped
    return deco
