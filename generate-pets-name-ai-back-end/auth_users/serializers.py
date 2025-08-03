from rest_framework import serializers
from .models import AuthUsers, OneTimePassword
from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from .utils import Google, register_social_user, login_social_user
from django.utils.encoding import smart_str, smart_bytes, force_str
from django.contrib.sites.shortcuts import get_current_site
from django.contrib.auth.hashers import check_password
from django.urls import reverse
from .utils import send_normal_email
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken, TokenError, AccessToken

class UserSerializer(serializers.ModelSerializer):
  class Meta:
    model=AuthUsers
    fields=["email", "first_name", "last_name", "is_active", "date_joined", "last_login", "auth_provider"]

class UserRegisterSerializer(serializers.ModelSerializer):
  password=serializers.CharField(max_length=68, min_length=6, write_only=True)
  password2=serializers.CharField(max_length=68, min_length=6, write_only=True)

  class Meta:
    model=AuthUsers
    fields=["email", "first_name", "last_name", "password", "password2"]

  def validate(self, attrs):
    password=attrs.get('password', '')
    password2=attrs.get('password2', '')

    if password != password2:
      raise serializers.ValidationError('Passwords do not match')
    return attrs
  
  def create(self, validated_data):
    user=AuthUsers.objects.create_user(
      email=validated_data['email'],
      first_name=validated_data.get('first_name'),
      last_name=validated_data.get('last_name'),
      password=validated_data.get('password')
    )

    return user

class LoginSerializer(serializers.ModelSerializer):
  email=serializers.EmailField(max_length=255, min_length=6)
  password=serializers.CharField(max_length=68, write_only=True)
  full_name=serializers.CharField(max_length=255, read_only=True)
  access_token=serializers.CharField(max_length=255, read_only=True)
  refresh_token=serializers.CharField(max_length=255, read_only=True)

  class Meta:
    model=AuthUsers
    fields=['email', 'password', 'full_name', 'access_token', 'refresh_token']

  def validate(self, attrs):
    email=attrs.get('email')
    password=attrs.get('password')
    request=self.context.get('request')
    user=authenticate(request, email=email, password=password)

    if not user:
      raise AuthenticationFailed('invalid credentials try again')
    
    if not user.is_verified:
      raise AuthenticationFailed('Email is not verified')
  
    user_tokens=user.tokens()

    return {
      'email': user.email,
      'full_name': user.get_full_name,
      'access_token': str(user_tokens.get('access')),
      'refresh_token': str(user_tokens.get('refresh'))
    }

class GoogleSignUpSerializer(serializers.Serializer):
  access_token=serializers.CharField(min_length=6)

  def validate_access_token(self, access_token):
    google_user_data=Google.validate(access_token)

    try:
      user_id=google_user_data['sub']
    except:
      raise serializers.ValidationError('this token is invalid or has expired')
  
    if google_user_data['aud'] != settings.GOOGLE_CLIENT_ID:
      raise AuthenticationFailed(detail='could not verify user')
    
    email=google_user_data['email']
    first_name=google_user_data['given_name']
    last_name=google_user_data['family_name']
    provider='google'

    return register_social_user(provider=provider, email=email, first_name=first_name, last_name=last_name)
  

class GoogleSignInSerializer(serializers.Serializer):
  access_token=serializers.CharField(min_length=6)

  def validate_access_token(self, access_token):
    google_user_data=Google.validate(access_token)

    try:
      user_id=google_user_data['sub']
    except:
      raise serializers.ValidationError('this token is invalid or has expired')
    
    if google_user_data['aud'] != settings.GOOGLE_CLIENT_ID:
      raise AuthenticationFailed(detail='could not verify user')

    email=google_user_data['email']
    first_name=google_user_data['given_name']
    last_name=google_user_data['family_name']
    provider='google'

    return login_social_user(email=email, password=settings.SOCIAL_AUTH_PASSWORD)

class PasswordResetRequestSerializer(serializers.Serializer):
  email=serializers.EmailField(max_length=255)

  class Meta:
    fields=['email']

  def validate(self, attrs):
    email=attrs.get('email')
    if AuthUsers.objects.filter(email=email).exists():
      user=AuthUsers.objects.get(email=email)
      uidb64=urlsafe_base64_encode(smart_bytes(user.id))
      token=PasswordResetTokenGenerator().make_token(user)
      request=self.context.get('request')
      site_domain=get_current_site(request).domain
      url=f"password-reset-confirm/{uidb64}/{token}"
      abslink=f'http://localhost:5173/{url}'
      email_body=f"Hi use the link below to reset your password '\n {abslink}"
      data={
        'email_body':email_body,
        'email_subject': 'Reset your password',
        'to_email': user.email
      }
      send_normal_email(data)

    return super().validate(attrs)
  
class SetNewPasswordSerializer(serializers.Serializer):
  password=serializers.CharField(max_length=100, min_length=6, write_only=True)
  confirm_password=serializers.CharField(max_length=100, min_length=6, write_only=True)
  uidb64=serializers.CharField(write_only=True)
  token=serializers.CharField(write_only=True)

  class Meta: 
    fields = ['password', 'confirm_password', 'uidb64', 'token']

  def validate(self, attrs):
    try:
      token=attrs.get('token')
      uidb64=attrs.get('uidb64')
      password=attrs.get('password')
      confirm_password=attrs.get('confirm_password')

      user_id=force_str(urlsafe_base64_decode(uidb64))
      user=AuthUsers.objects.get(id=user_id)

      if not PasswordResetTokenGenerator().check_token(user, token):
        raise AuthenticationFailed('reset link is invalid or has expired', 401)
          
      if user.check_password(password):
        raise AuthenticationFailed('same password as before')

      if password != confirm_password:
        raise AuthenticationFailed('passwords do not match')
        
      user.set_password(password)
      user.save()
      return user
  
    except Exception as e :
      raise AuthenticationFailed('link is invalid or has expired')
    
class ChangePasswordSerializer(serializers.Serializer):
  token=serializers.CharField(write_only=True)
  current_password=serializers.CharField(max_length=100, min_length=6, write_only=True)
  new_password=serializers.CharField(max_length=100, min_length=6, write_only=True)
  confirm_new_password=serializers.CharField(max_length=100, min_length=6, write_only=True)
  class Meta:
    fields = ['current_password', 'new_password', 'confirm_new_password', 'token']

  def validate(self, attrs):
    token=attrs.get('token')
    current_password=attrs.get('current_password')
    new_password=attrs.get('new_password')
    confirm_new_password=attrs.get('confirm_new_password')

    access_token = AccessToken(token=token)
    payload = access_token.payload

    user=AuthUsers.objects.get(id=payload.get('user_id'))

    if not user.check_password(current_password):
      raise AuthenticationFailed('current password is not the same')
    
    if user.check_password(new_password):
      raise AuthenticationFailed('same password as before')

    if new_password != confirm_new_password:
      raise AuthenticationFailed('password do not match')
    
    user.set_password(new_password)
    user.save()
    return user
  
class LogoutUserSerializer(serializers.Serializer):
  refresh_token=serializers.CharField()

  default_error_messages={
    'bad_token': ('Token is invalid or has expired')
  }

  def validate(self, attrs):
    self.token=attrs.get('refresh_token')
    return attrs
  
  def save(self, **kwargs):
    try:
      token=RefreshToken(self.token)
      token.blacklist()
    except TokenError:
      return self.fail('bad_token')