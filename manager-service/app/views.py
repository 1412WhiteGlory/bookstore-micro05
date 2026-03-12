from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Manager, Report
from .serializers import ManagerSerializer, ReportSerializer
import requests


class ManagerListCreate(APIView):
    """
    GET: List all managers
    POST: Create a new manager
    """
    def get(self, request):
        managers = Manager.objects.all()
        serializer = ManagerSerializer(managers, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = ManagerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ManagerDetail(APIView):
    """
    GET: Retrieve manager by ID
    PUT: Update manager
    DELETE: Delete manager
    """
    def get(self, request, pk):
        try:
            manager = Manager.objects.get(pk=pk)
            serializer = ManagerSerializer(manager)
            return Response(serializer.data)
        except Manager.DoesNotExist:
            return Response({'error': 'Manager not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request, pk):
        try:
            manager = Manager.objects.get(pk=pk)
            serializer = ManagerSerializer(manager, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Manager.DoesNotExist:
            return Response({'error': 'Manager not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def delete(self, request, pk):
        try:
            manager = Manager.objects.get(pk=pk)
            manager.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Manager.DoesNotExist:
            return Response({'error': 'Manager not found'}, status=status.HTTP_404_NOT_FOUND)


class ReportListCreate(APIView):
    """
    GET: List all reports
    POST: Create a new report
    """
    def get(self, request):
        reports = Report.objects.all()
        serializer = ReportSerializer(reports, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = ReportSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReportDetail(APIView):
    """
    GET: Retrieve report by ID
    """
    def get(self, request, pk):
        try:
            report = Report.objects.get(pk=pk)
            serializer = ReportSerializer(report)
            return Response(serializer.data)
        except Report.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)


class DashboardStats(APIView):
    """
    GET: Retrieve dashboard statistics (aggregated data from other services)
    """
    def get(self, request):
        try:
            # Aggregate data from multiple services
            stats = {
                'total_orders': 0,
                'total_revenue': 0,
                'total_customers': 0,
                'total_books': 0,
            }
            
            # Get order count from order-service
            try:
                order_response = requests.get('http://order-service:8000/orders/', timeout=5)
                if order_response.status_code == 200:
                    orders = order_response.json()
                    stats['total_orders'] = len(orders)
                    stats['total_revenue'] = sum([order.get('total_amount', 0) for order in orders])
            except:
                pass
            
            # Get customer count from customer-service
            try:
                customer_response = requests.get('http://customer-service:8000/customers/', timeout=5)
                if customer_response.status_code == 200:
                    stats['total_customers'] = len(customer_response.json())
            except:
                pass
            
            # Get book count from book-service
            try:
                book_response = requests.get('http://book-service:8000/books/', timeout=5)
                if book_response.status_code == 200:
                    stats['total_books'] = len(book_response.json())
            except:
                pass
            
            return Response(stats)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
