import requests
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from decouple import config

User = get_user_model()


def get_google_access_token(code: str):
    client_id = config("GOOGLE_CLIENT_ID", default="")
    client_secret = config("GOOGLE_CLIENT_SECRET", default="")
    if not client_id or not client_secret:
        raise ValueError("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must be set in .env")

    token_url = "https://oauth2.googleapis.com/token"
    payload = {
        "code": code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": config("GOOGLE_REDIRECT_URI", default="http://localhost:8000"),
        "grant_type": "authorization_code",
    }

    response = requests.post(token_url, data=payload, timeout=20)
    response.raise_for_status()
    token_data = response.json()

    if "access_token" not in token_data:
        raise ValueError(f"Failed to get access token from Google: {token_data}")

    return token_data["access_token"]


def get_google_user_info(access_token: str):
    user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(user_info_url, headers=headers, timeout=20)
    response.raise_for_status()
    user_data = response.json()

    if not user_data.get("email"):
        raise ValueError("Google account does not provide an email.")

    return user_data


def google_auth_service(code: str):
    google_access_token = get_google_access_token(code)
    user_data = get_google_user_info(google_access_token)

    email = user_data.get("email")
    is_new_user = False

    user = User.objects.filter(email=email).first()
    if not user:
        user = User.objects.create_user(
            email=email,
            role="student",
            first_name=user_data.get("given_name", ""),
            last_name=user_data.get("family_name", ""),
        )
        user.set_unusable_password()
        user.save(update_fields=["password", "first_name", "last_name", "role"])
        is_new_user = True

    refresh = RefreshToken.for_user(user)

    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "is_new_user": is_new_user,
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
        },
    }