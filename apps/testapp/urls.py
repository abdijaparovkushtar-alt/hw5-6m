from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.testapp.views import (
    CustomTokenObtainPairView,
    GoogleAuthView,
    LessonListCreateView,
    LessonDetailView,
    LoginView,
    LogoutView,
    RegisterView,
    UserProfileView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('auth/jwt/create/', CustomTokenObtainPairView.as_view(), name='jwt_create'),
    path('auth/jwt/refresh/', TokenRefreshView.as_view(), name='jwt_refresh'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('auth/google/', GoogleAuthView.as_view(), name='google_auth'),
    
    # API v1 - Lessons endpoints
    path('lessons/', LessonListCreateView.as_view(), name='lesson-list-create'),
    path('lessons/<int:lesson_id>/', LessonDetailView.as_view(), name='lesson-detail'),
]