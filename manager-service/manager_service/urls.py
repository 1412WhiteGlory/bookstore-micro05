from django.contrib import admin
from django.urls import path
from app.views import (
    ManagerListCreate,
    ManagerDetail,
    ReportListCreate,
    ReportDetail,
    DashboardStats
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('managers/', ManagerListCreate.as_view(), name='manager-list-create'),
    path('managers/<int:pk>/', ManagerDetail.as_view(), name='manager-detail'),
    path('reports/', ReportListCreate.as_view(), name='report-list-create'),
    path('reports/<int:pk>/', ReportDetail.as_view(), name='report-detail'),
    path('dashboard/', DashboardStats.as_view(), name='dashboard-stats'),
]
