from rest_framework.permissions import BasePermission

from .models import GatewayAdmin


# ==========================================================
# 1. PORTAL ROLE CONFIGURATION
# ==========================================================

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
                "key": "product_list",
                "label": "Product List",
                "route": "/product-list",
                "permission": "product_list.view",
            },
            {
                "key": "settings",
                "label": "Settings",
                "route": "/settings",
                "permission": "settings.view",
            },
            {
                "key": "add_to_cart",
                "label": "Add to Cart",
                "route": "/add-to-cart",
                "permission": "add_to_cart.view",
            },
        ],
        "permissions": [
            "dashboard.view",
            "customer_dashboard.view",
            "product_list.view",
            "settings.view",
            "add_to_cart.view",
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


# ==========================================================
# 2. PAYMENT GATEWAY ADMIN ROLE CONFIGURATION
# ==========================================================

GATEWAY_ADMIN_ROLE_CONFIG = {

    # ------------------------------------------------------
    # SUPER ADMIN
    # ------------------------------------------------------

    "super_admin": {

        "menus": [
            {
                "key": "dashboard",
                "label": "Dashboard",
                "route": "/dashboard",
                "permission": "dashboard.view",
            },
            {
                "key": "transactions",
                "label": "Transactions",
                "route": "/transactions",
                "permission": "transactions.view",
            },
            {
                "key": "merchants",
                "label": "Merchants",
                "route": "/merchants",
                "permission": "merchants.view",
            },
            {
                "key": "gateways",
                "label": "Gateway Management",
                "route": "/gateways",
                "permission": "gateways.view",
            },
            {
                "key": "refunds",
                "label": "Refunds",
                "route": "/refunds",
                "permission": "refunds.view",
            },
            {
                "key": "settlements",
                "label": "Settlements",
                "route": "/settlements",
                "permission": "settlements.view",
            },
            {
                "key": "reports",
                "label": "Reports",
                "route": "/reports",
                "permission": "reports.view",
            },
            {
                "key": "admins",
                "label": "Admin Management",
                "route": "/admins",
                "permission": "admins.view",
            },
            {
                "key": "settings",
                "label": "Settings",
                "route": "/settings",
                "permission": "settings.view",
            },
            {
                "key": "audit_logs",
                "label": "Audit Logs",
                "route": "/audit-logs",
                "permission": "audit_logs.view",
            },
        ],

        "permissions": ["*"],
    },


    # ------------------------------------------------------
    # ADMIN
    # ------------------------------------------------------

    "admin": {

        "menus": [
            {
                "key": "dashboard",
                "label": "Dashboard",
                "route": "/dashboard",
                "permission": "dashboard.view",
            },
            {
                "key": "transactions",
                "label": "Transactions",
                "route": "/transactions",
                "permission": "transactions.view",
            },
            {
                "key": "merchants",
                "label": "Merchants",
                "route": "/merchants",
                "permission": "merchants.view",
            },
            {
                "key": "refunds",
                "label": "Refunds",
                "route": "/refunds",
                "permission": "refunds.view",
            },
            {
                "key": "settlements",
                "label": "Settlements",
                "route": "/settlements",
                "permission": "settlements.view",
            },
            {
                "key": "reports",
                "label": "Reports",
                "route": "/reports",
                "permission": "reports.view",
            },
            {
                "key": "settings",
                "label": "Settings",
                "route": "/settings",
                "permission": "settings.view",
            },
            {
                "key": "audit_logs",
                "label": "Audit Logs",
                "route": "/audit-logs",
                "permission": "audit_logs.view",
            },
        ],

        "permissions": [
            "dashboard.view",

            "transactions.view",
            "transactions.update",

            "merchants.view",
            "merchants.update",

            "refunds.view",
            "refunds.create",
            "refunds.update",

            "settlements.view",
            "settlements.update",

            "reports.view",
            "reports.export",

            "settings.view",
            "settings.update",

            "audit_logs.view",
        ],
    },


    # ------------------------------------------------------
    # STAFF
    # ------------------------------------------------------

    "staff": {

        "menus": [
            {
                "key": "dashboard",
                "label": "Dashboard",
                "route": "/dashboard",
                "permission": "dashboard.view",
            },
            {
                "key": "transactions",
                "label": "Transactions",
                "route": "/transactions",
                "permission": "transactions.view",
            },
            {
                "key": "refunds",
                "label": "Refunds",
                "route": "/refunds",
                "permission": "refunds.view",
            },
            {
                "key": "reports",
                "label": "Reports",
                "route": "/reports",
                "permission": "reports.view",
            },
        ],

        "permissions": [
            "dashboard.view",

            "transactions.view",

            "refunds.view",

            "reports.view",
        ],
    },
}


# ==========================================================
# 3. COMMON PERMISSION HELPER
# ==========================================================

def has_role_permission(user, permission):

    if not isinstance(user, GatewayAdmin):
        return False

    if user.status != "active":
        return False

    role_config = GATEWAY_ADMIN_ROLE_CONFIG.get(user.role)

    if not role_config:
        return False

    permissions = role_config.get("permissions", [])

    return (
        "*" in permissions
        or permission in permissions
    )


# ==========================================================
# 4. PORTAL AUTHENTICATION PERMISSIONS
# ==========================================================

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


# ==========================================================
# 5. GATEWAY ADMIN AUTHENTICATION
# ==========================================================

class IsGatewayAdmin(BasePermission):
    """
    Allow active GatewayAdmin accounts only.
    """

    message = "Active Gateway Admin authentication is required."

    def has_permission(self, request, view):

        user = request.user

        return (
            isinstance(user, GatewayAdmin)
            and user.status == "active"
            and user.role in GATEWAY_ADMIN_ROLE_CONFIG
        )


# ==========================================================
# 6. GATEWAY ADMIN ROLE PERMISSIONS
# ==========================================================

class IsSuperAdmin(BasePermission):
    """
    Allow Super Admin only.
    """

    message = "Super Admin permission is required."

    def has_permission(self, request, view):

        user = request.user

        return (
            isinstance(user, GatewayAdmin)
            and user.status == "active"
            and user.role == "super_admin"
        )


class IsAdmin(BasePermission):
    """
    Allow Admin and Super Admin.
    """

    message = "Admin permission is required."

    def has_permission(self, request, view):

        user = request.user

        return (
            isinstance(user, GatewayAdmin)
            and user.status == "active"
            and user.role in ["super_admin", "admin"]
        )


class IsStaff(BasePermission):
    """
    Allow Staff accounts only.
    """

    message = "Staff permission is required."

    def has_permission(self, request, view):

        user = request.user

        return (
            isinstance(user, GatewayAdmin)
            and user.status == "active"
            and user.role == "staff"
        )


# ==========================================================
# 7. DYNAMIC GATEWAY PERMISSION
# ==========================================================

class HasGatewayPermission(BasePermission):
    """
    Check individual permission based on the admin role.

    The ViewSet must define:

        required_permission = "transactions.view"

    Or:

        permission_map = {
            "list": "transactions.view",
            "retrieve": "transactions.view",
            "create": "transactions.create",
            "update": "transactions.update",
            "destroy": "transactions.delete",
        }
    """

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):

        user = request.user

        if not isinstance(user, GatewayAdmin):
            return False

        if user.status != "active":
            return False

        permission = getattr(view, "required_permission", None)

        if not permission:
            action = getattr(view, "action", None)

            permission_map = getattr(view, "permission_map", {})

            permission = permission_map.get(action)

        if not permission:
            return False

        return has_role_permission(user, permission)