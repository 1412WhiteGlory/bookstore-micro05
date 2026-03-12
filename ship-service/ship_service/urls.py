from django.contrib import admin
from django.urls import path
from app.views import (
    ShipmentListCreate, 
    ShipmentDetail, 
    ShipmentByOrder,
    ShipmentTracking
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('shipments/', ShipmentListCreate.as_view(), name='shipment-list-create'),
    path('shipments/order/<int:order_id>/', ShipmentByOrder.as_view(), name='shipment-by-order'),
    path('shipments/track/<str:tracking_number>/', ShipmentTracking.as_view(), name='shipment-tracking'),
    path('shipments/<int:pk>/', ShipmentDetail.as_view(), name='shipment-detail'),
]
