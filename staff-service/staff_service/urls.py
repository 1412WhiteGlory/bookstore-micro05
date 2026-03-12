from django.contrib import admin
from django.urls import path
from app.views import StaffListCreate, StaffManageBooks

urlpatterns = [
    path('admin/', admin.site.urls),
    path('staff/', StaffListCreate.as_view()),
    path('staff/books/', StaffManageBooks.as_view()),
]
