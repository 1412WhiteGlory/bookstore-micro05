from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Category, BookCatalog
from .serializers import CategorySerializer, BookCatalogSerializer


class CategoryListCreate(APIView):
    """
    GET: List all categories
    POST: Create a new category
    """
    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryDetail(APIView):
    """
    GET: Retrieve category by ID
    PUT: Update category
    DELETE: Delete category
    """
    def get(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
            serializer = CategorySerializer(category)
            return Response(serializer.data)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
            serializer = CategorySerializer(category, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def delete(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
            category.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)


class BookCatalogListCreate(APIView):
    """
    GET: List all book-category mappings
    POST: Add a book to a category
    """
    def get(self, request):
        catalogs = BookCatalog.objects.all()
        serializer = BookCatalogSerializer(catalogs, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = BookCatalogSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BooksByCategory(APIView):
    """
    GET: Retrieve all books in a category
    """
    def get(self, request, category_id):
        catalogs = BookCatalog.objects.filter(category_id=category_id)
        serializer = BookCatalogSerializer(catalogs, many=True)
        return Response(serializer.data)


class CategoriesByBook(APIView):
    """
    GET: Retrieve all categories for a book
    """
    def get(self, request, book_id):
        catalogs = BookCatalog.objects.filter(book_id=book_id)
        serializer = BookCatalogSerializer(catalogs, many=True)
        return Response(serializer.data)


class FeaturedBooks(APIView):
    """
    GET: Retrieve all featured books
    """
    def get(self, request):
        catalogs = BookCatalog.objects.filter(is_featured=True).order_by('display_order')
        serializer = BookCatalogSerializer(catalogs, many=True)
        return Response(serializer.data)
