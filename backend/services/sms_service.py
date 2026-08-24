import logging
from flask import current_app
log=logging.getLogger(__name__)
def send_otp(phone,otp):
    if current_app.config['SMS_PROVIDER']=='twilio':
        from twilio.rest import Client
        Client(current_app.config['TWILIO_ACCOUNT_SID'],current_app.config['TWILIO_AUTH_TOKEN']).messages.create(to=phone,from_=current_app.config['TWILIO_PHONE_NUMBER'],body=f'Your Embellish verification code is {otp}.')
    elif current_app.config['ENVIRONMENT']=='production':raise RuntimeError('A production SMS provider must be configured.')
    else:log.info('Development OTP delivery requested for phone ending %s',phone[-4:])
