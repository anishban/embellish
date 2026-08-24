import secrets
from datetime import datetime,timedelta
from flask import current_app,request
from werkzeug.security import check_password_hash,generate_password_hash
from extensions import db
from models import OtpCode
from .security import normalize_phone
from .sms_service import send_otp
def issue_otp(phone,purpose):
    phone=normalize_phone(phone);now=datetime.utcnow();recent=OtpCode.query.filter_by(phone_number=phone,purpose=purpose).order_by(OtpCode.created_at.desc()).first()
    if recent and (now-recent.created_at).total_seconds()<current_app.config['OTP_RESEND_SECONDS']:raise ValueError('Please wait before requesting another code.')
    if OtpCode.query.filter(OtpCode.phone_number==phone,OtpCode.created_at>=now-timedelta(hours=1)).count()>=10:raise ValueError('OTP request limit reached. Please try again later.')
    otp=f'{secrets.randbelow(1000000):06d}';row=OtpCode(phone_number=phone,purpose=purpose,code_hash=generate_password_hash(otp),expires_at=now+timedelta(seconds=current_app.config['OTP_TTL_SECONDS']),request_ip=request.remote_addr);db.session.add(row);db.session.commit()
    try:send_otp(phone,otp)
    except Exception:db.session.delete(row);db.session.commit();raise RuntimeError('Unable to send verification code.')
    return phone
def consume_otp(phone,otp,purpose):
    phone=normalize_phone(phone);row=OtpCode.query.filter_by(phone_number=phone,purpose=purpose,consumed_at=None).order_by(OtpCode.created_at.desc()).first()
    if not row or row.expires_at<datetime.utcnow() or row.attempts>=current_app.config['OTP_MAX_ATTEMPTS']:raise ValueError('Verification code expired or invalid.')
    if not check_password_hash(row.code_hash,str(otp)):row.attempts+=1;db.session.commit();raise ValueError('Verification code expired or invalid.')
    row.consumed_at=datetime.utcnow();db.session.commit();return phone
