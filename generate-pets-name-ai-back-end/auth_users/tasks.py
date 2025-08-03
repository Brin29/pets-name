from celery import shared_task
from .models import AuthUsers, OneTimePassword

@shared_task
def removeUser(user_email):
  try:
    user = AuthUsers.objects.get(email=user_email) 
    otp = OneTimePassword.objects.get(user_id=user.id)
    if not user.is_verified:
      user.delete()
      otp.delete()
    else:
      return None
  except AuthUsers.DoesNotExist:
    print(f"No se encontró ningún usuario con el email: {user_email}")
    return None