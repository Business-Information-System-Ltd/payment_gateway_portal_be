
from django.core import signing
from django.conf import settings

from rest_framework.authentication import (
    BaseAuthentication,
    get_authorization_header,
)
from rest_framework.exceptions import AuthenticationFailed

from .models import Merchant, Customer


class PortalPrincipal:
    """
    Represents an authenticated Merchant or Customer.
    This is not a Django auth.User model.
    """

    def __init__(self, account, role):
        self.account = account
        self.role = role
        self.id = account.pk
        self.pk = account.pk

        self.is_authenticated = True
        self.is_anonymous = False
        self.is_staff = False
        self.is_superuser = False

        self.email = account.email

    def __str__(self):
        return f"{self.role}:{self.id}"


class PortalTokenAuthentication(BaseAuthentication):

    def authenticate(self, request):

        auth_header = get_authorization_header(request).split()

        
        if not auth_header:
            return None

        if len(auth_header) != 2:
            raise AuthenticationFailed(
                "Invalid Authorization header."
            )

        if auth_header[0].lower() != b"bearer":
            raise AuthenticationFailed(
                "Authorization scheme must be Bearer."
            )

        try:
            token = auth_header[1].decode("utf-8")
        except UnicodeDecodeError:
            raise AuthenticationFailed(
                "Invalid authentication token."
            )

        max_age = getattr(
            settings,
            "PORTAL_TOKEN_MAX_AGE",
            60 * 60 * 24 * 7,
        )

        try:
            payload = signing.loads(
                token,
                salt="merchant-auth",
                max_age=max_age,
            )

            if payload.get("type") != "merchant":
                raise AuthenticationFailed(
                    "Invalid merchant token."
                )

            merchant_id = payload.get("merchant_id")

            if merchant_id is None:
                raise AuthenticationFailed(
                    "Invalid merchant token payload."
                )

            merchant = Merchant.objects.filter(
                pk=merchant_id
            ).first()

            if merchant is None:
                raise AuthenticationFailed(
                    "Merchant account not found."
                )

            principal = PortalPrincipal(
                account=merchant,
                role="merchant",
            )

            return principal, payload

        except signing.SignatureExpired:
            raise AuthenticationFailed(
                "Authentication token has expired. Please login again."
            )

        except signing.BadSignature:
            pass

        try:
            payload = signing.loads(
                token,
                salt="customer-auth",
                max_age=max_age,
            )

            if payload.get("type") != "customer":
                raise AuthenticationFailed(
                    "Invalid customer token."
                )

            customer_id = payload.get("customer_id")

            if customer_id is None:
                raise AuthenticationFailed(
                    "Invalid customer token payload."
                )

            customer = Customer.objects.filter(
                pk=customer_id
            ).first()

            if customer is None:
                raise AuthenticationFailed(
                    "Customer account not found."
                )

            principal = PortalPrincipal(
                account=customer,
                role="customer",
            )

            return principal, payload

        except signing.SignatureExpired:
            raise AuthenticationFailed(
                "Authentication token has expired. Please login again."
            )

        except signing.BadSignature:
            raise AuthenticationFailed(
                "Invalid authentication token."
            )

    def authenticate_header(self, request):
        return "Bearer"
