from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from apps.testapp.models import Lesson

User = get_user_model()


class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Lesson."""
    views_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Lesson
        fields = ['id', 'title', 'description', 'views_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'views_count', 'created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'role']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=8)

    class Meta:
        model = User
        fields = ['email', 'password', 'role']

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email'

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        token['role'] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'id': self.user.id,
            'email': self.user.email,
            'role': self.user.role,
        }
        return data


class GoogleAuthSerializer(serializers.Serializer):
    code = serializers.CharField(required=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        return attrs

    def save(self, **kwargs):
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken(self.validated_data['refresh'])
        refresh.blacklist()
        return refresh
