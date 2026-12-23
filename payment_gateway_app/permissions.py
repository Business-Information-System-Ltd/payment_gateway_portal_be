
from rest_framework.permissions import BasePermission


PORTAL_ROLE_CONFIG = {
    "customer": {
        "menus": [
            {
                "key": "dashboard",
                "label": "Dashboard",
                "route": "/dashboard",
                "permission": "dashboard.view",
            },
            {
                "key": "customer_dashboard",
                "label": "Customer Dashboard",
                "route": "/customer-dashboard",
                "permission": "customer_dashboard.view",
            },
            {
                "key": "settings",
                "label": "Settings",
                "route": "/settings",
                "permission": "settings.view",
            },
        ],

        "permissions": [
            "dashboard.view",
            "customer_dashboard.view",
            "settings.view",
        ],
    },

    "merchant": {
        "menus": [
            {
                "key": "dashboard",
                "label": "Dashboard",
                "route": "/dashboard",
                "permission": "dashboard.view",
            },
            {
                "key": "customer_order",
                "label": "Customer Order",
                "route": "/customer-orders",
                "permission": "customer_order.view",
            },
            {
                "key": "settings",
                "label": "Settings",
                "route": "/settings",
                "permission": "settings.view",
            },
            {
                "key": "settlement",
                "label": "Settlement",
                "route": "/settlement",
                "permission": "settlement.view",
            },
             {
                "key": "product",
                "label": "Product",
                "route": "/product",
                "permission": "product.view",
            },
        ],

        "permissions": [
            "dashboard.view",
            "customer_order.view",
            "settings.view",
            
            "settlement.view",
            "product.view",
            
        ],
    },
}

class IsPortalUser(BasePermission):
    """
    Allow authenticated Merchant or Customer accounts.
    """

    message = "Portal authentication is required."

    def has_permission(self, request, view):

        user = request.user

        return (
            getattr(user, "is_authenticated", False)
            and getattr(user, "role", None) in PORTAL_ROLE_CONFIG
        )


class IsMerchant(BasePermission):
    """
    Allow Merchant accounts only.
    """

    message = "Merchant permission is required."

    def has_permission(self, request, view):

        return (
            getattr(request.user, "is_authenticated", False)
            and getattr(request.user, "role", None) == "merchant"
        )


class IsCustomer(BasePermission):
    """
    Allow Customer accounts only.
    """

    message = "Customer permission is required."

    def has_permission(self, request, view):

        return (
            getattr(request.user, "is_authenticated", False)
            and getattr(request.user, "role", None) == "customer"
        )
