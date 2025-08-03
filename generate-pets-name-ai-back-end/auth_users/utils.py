import random
from django.core.mail import EmailMessage
from .models import AuthUsers, OneTimePassword
from google.oauth2 import id_token
from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from google.auth.transport import requests
from django.conf import settings
from django.utils import timezone

def generateOtp():
  otp=""
  for i in range(6):
    otp += str(random.randint(1, 9))

  return otp

def send_code_to_user(email):
  Subject="One time passcode for Email verification"
  otp_code=generateOtp()
  user=AuthUsers.objects.get(email=email)
  current_site="myAuth.com"
  email_body=f"Hi {user.first_name} thanks for signin up on {current_site} please verify your email with the \n one time passcode {otp_code}"
  from_email=settings.DEFAULT_FROM_EMAIL

  OneTimePassword.objects.create(user=user, code=otp_code, expiration_at=timezone.now() + timezone.timedelta(minutes=20))

  send_email=EmailMessage(subject=Subject, body=email_body, from_email=from_email, to=[email])
  send_email.send(fail_silently=True)

def send_normal_email(data):
  email=EmailMessage(
    subject=data['email_subject'],
    body=data['email_body'],
    from_email=settings.EMAIL_HOST_USER,
    to=[data['to_email']]
  )
  email.send()

# metodo estatica
class Google():

  @staticmethod
  def validate(access_token):
    try:
      id_info=id_token.verify_oauth2_token(access_token, requests.Request())
      if 'accounts.google.com' in id_info['iss']:
        return id_info
      
    except Exception as e:
      return 'Token is invalid or has expired'
    
def login_social_user(email, password):
  user=authenticate(email=email, password=password)
  user_tokens=user.tokens()

  return {
    'email': user.email,
    'full_name': user.get_full_name,
    'access_token': str(user_tokens.get('access')),
    'refresh_token': str(user_tokens.get('refresh'))
  }

def register_social_user(provider, email, first_name, last_name):
  user=AuthUsers.objects.filter(email=email)

  if user.exists():
    if provider == user[0].auth_provider:
      result = login_social_user(email, settings.SOCIAL_AUTH_PASSWORD)
      return result
    else:
      raise AuthenticationFailed(
        detail=f'please continue your login with {user[0].auth_provider}'
      )
  
  else:
    new_user={
      'email': email,
      'first_name': first_name,
      'last_name': last_name,
      'password': settings.SOCIAL_AUTH_PASSWORD
    }
  
  register_user=AuthUsers.objects.create_user(**new_user)
  register_user.auth_provider=provider
  register_user.is_verified=True
  register_user.save()
  result=login_social_user(email=register_user.email, password=settings.SOCIAL_AUTH_PASSWORD)
  return result