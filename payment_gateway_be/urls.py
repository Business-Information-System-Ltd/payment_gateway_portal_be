from django.contrib import admin
from django.urls import path, include
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


# @api_view(["GET"])
# @permission_classes([AllowAny])
# def api_root(request):
#     return Response({
#         "message": "Payment Gateway API is running",
#         "gateways": "/api/gateways/",
#         "merchants": "/api/merchants/",
#         "payments": "/api/payments/",
#         "orders": "/api/orders/",
#         "transactions": "/api/transactions/",
#     })


urlpatterns = [
    path("admin/", admin.site.urls),
    # path("api/", api_root),
    path("api/", include("payment_gateway_app.urls")),
]