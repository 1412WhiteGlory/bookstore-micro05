from django.contrib import admin
from django.urls import path
from app.views import (
    RecommendationsForCustomer,
    RecommendationDetail,
    UserPreferenceView,
    TrendingBooks,
    SimilarBooks
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('recommendations/customer/<int:customer_id>/', RecommendationsForCustomer.as_view(), name='recommendations-for-customer'),
    path('recommendations/<int:pk>/', RecommendationDetail.as_view(), name='recommendation-detail'),
    path('preferences/customer/<int:customer_id>/', UserPreferenceView.as_view(), name='user-preference'),
    path('trending/', TrendingBooks.as_view(), name='trending-books'),
    path('similar/<int:book_id>/', SimilarBooks.as_view(), name='similar-books'),
]
