from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Recommendation, UserPreference
from .serializers import RecommendationSerializer, UserPreferenceSerializer
import requests
import random


class RecommendationsForCustomer(APIView):
    """
    GET: Get AI-generated recommendations for a customer
    """
    def get(self, request, customer_id):
        try:
            # Get existing recommendations
            recommendations = Recommendation.objects.filter(customer_id=customer_id)[:10]
            
            # If no recommendations exist, generate new ones
            if not recommendations.exists():
                self._generate_recommendations(customer_id)
                recommendations = Recommendation.objects.filter(customer_id=customer_id)[:10]
            
            serializer = RecommendationSerializer(recommendations, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _generate_recommendations(self, customer_id):
        """Generate mock AI recommendations based on user preferences and behavior"""
        try:
            # Get all books from book-service
            book_response = requests.get('http://book-service:8000/books/', timeout=5)
            if book_response.status_code != 200:
                return
            
            books = book_response.json()
            
            # Get user preferences
            try:
                preferences = UserPreference.objects.get(customer_id=customer_id)
            except UserPreference.DoesNotExist:
                preferences = None
            
            # Generate recommendations with random scores (mock AI)
            for book in books[:10]:  # Recommend top 10 books
                score = random.uniform(0.5, 1.0)
                reason = random.choice([
                    'Based on your reading history',
                    'Popular in your favorite category',
                    'Highly rated by similar users',
                    'Trending now',
                    'Matches your preferences'
                ])
                
                Recommendation.objects.get_or_create(
                    customer_id=customer_id,
                    book_id=book['id'],
                    defaults={'score': score, 'reason': reason}
                )
        except Exception as e:
            print(f"Error generating recommendations: {e}")


class RecommendationDetail(APIView):
    """
    PUT: Update recommendation (track clicks/purchases)
    """
    def put(self, request, pk):
        try:
            recommendation = Recommendation.objects.get(pk=pk)
            serializer = RecommendationSerializer(recommendation, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Recommendation.DoesNotExist:
            return Response({'error': 'Recommendation not found'}, status=status.HTTP_404_NOT_FOUND)


class UserPreferenceView(APIView):
    """
    GET: Get user preferences
    POST: Create/update user preferences
    """
    def get(self, request, customer_id):
        try:
            preference = UserPreference.objects.get(customer_id=customer_id)
            serializer = UserPreferenceSerializer(preference)
            return Response(serializer.data)
        except UserPreference.DoesNotExist:
            return Response({'error': 'User preferences not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def post(self, request, customer_id):
        data = request.data.copy()
        data['customer_id'] = customer_id
        
        try:
            preference = UserPreference.objects.get(customer_id=customer_id)
            serializer = UserPreferenceSerializer(preference, data=data, partial=True)
        except UserPreference.DoesNotExist:
            serializer = UserPreferenceSerializer(data=data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TrendingBooks(APIView):
    """
    GET: Get trending books based on reviews and purchases
    """
    def get(self, request):
        try:
            # Get all books
            book_response = requests.get('http://book-service:8000/books/', timeout=5)
            if book_response.status_code != 200:
                return Response({'error': 'Cannot fetch books'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            books = book_response.json()
            
            # Mock trending algorithm - randomly select books
            trending = random.sample(books, min(5, len(books)))
            
            return Response(trending)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SimilarBooks(APIView):
    """
    GET: Get books similar to a given book
    """
    def get(self, request, book_id):
        try:
            # Get all books
            book_response = requests.get('http://book-service:8000/books/', timeout=5)
            if book_response.status_code != 200:
                return Response({'error': 'Cannot fetch books'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            books = book_response.json()
            
            # Filter out the current book and randomly select similar ones
            filtered_books = [b for b in books if b['id'] != book_id]
            similar = random.sample(filtered_books, min(5, len(filtered_books)))
            
            return Response(similar)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
