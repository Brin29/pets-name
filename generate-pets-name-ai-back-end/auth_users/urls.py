from django.urls import path
from .views import MySelfView, RegisterUserView, VerifyUserEmail, LogoutUserView, LoginUserView, GoogleSignUpView, PasswordResetConfirm, ChangePasswordView, SetNewPassword, PasswordResetRequestView, GoogleSignInView, EditUserView, DeleteUserView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns=[
  path('register/', RegisterUserView.as_view(), name='register'),
  path('login/', LoginUserView.as_view(), name='login'),
  path('profile/', MySelfView.as_view(), name='profile'),
  path('verify-email/', VerifyUserEmail.as_view(), name='verify-email'),
  path('google-register/', GoogleSignUpView.as_view(), name='google-register'),
  path('google-login/', GoogleSignInView.as_view(), name='google-login'),
  path('change-password/', ChangePasswordView.as_view(), name='change-password'),
  path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
  path('password-reset-confirm/<uidb64>/<token>/', PasswordResetConfirm.as_view(), name='password-reset-confirm'),
  path('set-new-password/', SetNewPassword.as_view(), name='set-new-password'),
  path('logout/',  LogoutUserView.as_view(), name='logout'),
  path('token/refresh/', TokenRefreshView.as_view(), name='refresh-token'),
  path('edit/<int:id>/', EditUserView.as_view(), name='edit'),
  path('delete/<int:id>/', DeleteUserView.as_view(), name='delete')
]