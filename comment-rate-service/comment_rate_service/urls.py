from django.contrib import admin
from django.urls import path
from app.views import (
    ReviewListCreate,
    ReviewDetail,
    ReviewByBook,
    ReviewByCustomer,
    BookRatingStats
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('reviews/', ReviewListCreate.as_view(), name='review-list-create'),
    path('reviews/<int:pk>/', ReviewDetail.as_view(), name='review-detail'),
    path('reviews/book/<int:book_id>/', ReviewByBook.as_view(), name='review-by-book'),
    path('reviews/customer/<int:customer_id>/', ReviewByCustomer.as_view(), name='review-by-customer'),
    path('books/<int:book_id>/stats/', BookRatingStats.as_view(), name='book-rating-stats'),
]
