from django.shortcuts import render
from rest_framework.generics import GenericAPIView
from .serializers import UserSerializer, ChangePasswordSerializer, UserRegisterSerializer, LogoutUserSerializer, PasswordResetRequestSerializer,LoginSerializer, GoogleSignUpSerializer, GoogleSignInSerializer, SetNewPasswordSerializer
from .utils import send_code_to_user
from rest_framework.response import Response
from rest_framework import status
from .models import OneTimePassword, AuthUsers
from django.utils.encoding import smart_str, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from .tasks import removeUser

# Create your views here.
class RegisterUserView(GenericAPIView):
  serializer_class = UserRegisterSerializer

  def post(self, request):
    user_data=request.data
    serializer=self.serializer_class(data=user_data)

    if serializer.is_valid(raise_exception=True):
      serializer.save()
      user=serializer.data
      send_code_to_user(user['email'])
      first_name = user_data['first_name']
      removeUser.apply_async(kwargs={"user_email":user['email']}, countdown=1200)
      return Response({
        'data': user,
        'message': f'hi {first_name} thanks for signing up a passcode'
      }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class MySelfView(GenericAPIView):
  permission_classes=[IsAuthenticated]
  
  def get(self, request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)

class VerifyUserEmail(GenericAPIView):
  def post(self, request):
    otpcode=request.data.get('otp')
    try:
      user_code_obj=OneTimePassword.objects.get(code=otpcode)
      user=user_code_obj.user

      if not user.is_verified:
        user.is_verified=True
        user.save()
        return Response({
          'message': 'Account email verified successfully'
        }, status=status.HTTP_200_OK)

      return Response({
        'message': 'code is invalid user already verified'
      }, status=status.HTTP_204_NO_CONTENT)
      
    except OneTimePassword.DoesNotExist:
      return Response({
        'message': 'passcode not provided or passcode is expired'
      }, status=status.HTTP_404_NOT_FOUND)
    
class LoginUserView(GenericAPIView):
  serializer_class=LoginSerializer
  
  def post(self, request):
    serializer=self.serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
  
class GoogleSignUpView(GenericAPIView):
  serializer_class=GoogleSignUpSerializer

  def post(self, request):
    serializer=self.serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)

    data=((serializer.validated_data)['access_token'])
    return Response(data, status=status.HTTP_200_OK)

class GoogleSignInView(GenericAPIView):
  serializer_class=GoogleSignInSerializer

  def post(self, request):
    serializer=self.serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)

    data=((serializer.validated_data)['access_token'])
    return Response(data, status=status.HTTP_200_OK)

class PasswordResetRequestView(GenericAPIView):
  serializer_class=PasswordResetRequestSerializer

  def post(self, request):
    serializer=self.serializer_class(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    return Response({
      'message': 'a link has been sent to yout email to reset your password'
    }, status=status.HTTP_200_OK)
  
class PasswordResetConfirm(GenericAPIView):
  def get(self, request, uidb64, token):
    try:
      user_id=smart_str(urlsafe_base64_decode(uidb64))
      user=AuthUsers.objects.get(id=user_id)
      if not PasswordResetTokenGenerator().check_token(user, token):
        return Response({
          'message': 'token is invalid or has expired'
        }, status=status.HTTP_200_OK) 
      return Response({
        'success': True,
        'message': 'credentials is valid',
        'uidb64': uidb64,
        'token': token
      }, status=status.HTTP_200_OK)
    
    except DjangoUnicodeDecodeError:
      return Response({'message': 'token is invalid or has expired'}, status=status.HTTP_401_UNAUTHORIZED)
    
class SetNewPassword(GenericAPIView):
  serializer_class=SetNewPasswordSerializer

  def patch(self, request):
    serializer=self.serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({
      'message': 'password reset successfull'
    }, status=status.HTTP_200_OK)

class ChangePasswordView(GenericAPIView):
  serializer_class=ChangePasswordSerializer

  def patch(self, request):
    serializer=self.serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({
      'message': 'password change successfull'
    }, status=status.HTTP_200_OK)

class LogoutUserView(GenericAPIView):
  serializer_class=LogoutUserSerializer
  permission_classes=[IsAuthenticated]

  def post(self, request):
    serializer=self.serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(status=status.HTTP_200_OK)
  
class EditUserView(GenericAPIView):
  serializer_class=UserSerializer
  permission_classes=[IsAuthenticated]
  
  def patch(self, request, id):
    user = AuthUsers.objects.get(id=id)
    serializer = self.serializer_class(user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(status=status.HTTP_200_OK)

class DeleteUserView(GenericAPIView):
  permission_classes=[IsAuthenticated]

  def delete(self, request, id, format=None):
    user=AuthUsers.objects.get(id=id)
    user.delete()

    return Response({
      'message': 'Delete with successfull'
    }, status=status.HTTP_200_OK)