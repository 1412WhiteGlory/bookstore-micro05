from django.contrib import admin
from django.urls import path
from app.views import (
    CategoryListCreate,
    CategoryDetail,
    BookCatalogListCreate,
    BooksByCategory,
    CategoriesByBook,
    FeaturedBooks
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('categories/', CategoryListCreate.as_view(), name='category-list-create'),
    path('categories/<int:pk>/', CategoryDetail.as_view(), name='category-detail'),
    path('catalogs/', BookCatalogListCreate.as_view(), name='catalog-list-create'),
    path('catalogs/category/<int:category_id>/', BooksByCategory.as_view(), name='books-by-category'),
    path('catalogs/book/<int:book_id>/', CategoriesByBook.as_view(), name='categories-by-book'),
    path('featured/', FeaturedBooks.as_view(), name='featured-books'),
]
