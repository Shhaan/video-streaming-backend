from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.conf import settings
import jwt
from jwt import InvalidTokenError,InvalidKeyError 
from .models import LocalUser
 
class MicroserviceJWTAuthentication(BaseAuthentication):

    def authenticate(self, request): 
        auth_header = request.COOKIES.get("access_token")
 
        if not auth_header:
            return None  

        try:
            token = auth_header  

            payload = jwt.decode(
                token,
                settings.SIMPLE_JWT['VERIFYING_KEY'],
                algorithms=settings.SIMPLE_JWT['ALGORITHM'] 
            )

        except InvalidTokenError:
            raise AuthenticationFailed("Invalid or expired token")
        except InvalidKeyError:
            raise AuthenticationFailed("Invalid public key")
        if "sub" not in payload:
            raise AuthenticationFailed("Invalid token payload")

        user = LocalUser.objects.filter(user_id=payload.get("sub")).first()

        if not user:
            raise AuthenticationFailed("User not found")

        return (user, token)
