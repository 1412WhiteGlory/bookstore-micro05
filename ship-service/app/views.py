from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Shipment
from .serializers import ShipmentSerializer
from datetime import datetime, timedelta
import random
import string


class ShipmentListCreate(APIView):
    """
    GET: List all shipments
    POST: Create a new shipment
    """
    def get(self, request):
        shipments = Shipment.objects.all()
        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = ShipmentSerializer(data=request.data)
        if serializer.is_valid():
            shipment = serializer.save()
            
            # Generate tracking number
            shipment.tracking_number = 'TRACK' + ''.join(random.choices(string.digits, k=12))
            
            # Set estimated delivery (3-7 days from now)
            shipment.estimated_delivery = datetime.now() + timedelta(days=random.randint(3, 7))
            
            # Set status to in_transit
            shipment.status = 'in_transit'
            
            shipment.save()
            
            return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ShipmentDetail(APIView):
    """
    GET: Retrieve shipment by ID
    PUT: Update shipment status
    """
    def get(self, request, pk):
        try:
            shipment = Shipment.objects.get(pk=pk)
            serializer = ShipmentSerializer(shipment)
            return Response(serializer.data)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request, pk):
        try:
            shipment = Shipment.objects.get(pk=pk)
            serializer = ShipmentSerializer(shipment, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)


class ShipmentByOrder(APIView):
    """
    GET: Retrieve shipment by order_id
    """
    def get(self, request, order_id):
        shipments = Shipment.objects.filter(order_id=order_id)
        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)


class ShipmentTracking(APIView):
    """
    GET: Track shipment by tracking number
    """
    def get(self, request, tracking_number):
        try:
            shipment = Shipment.objects.get(tracking_number=tracking_number)
            serializer = ShipmentSerializer(shipment)
            return Response(serializer.data)
        except Shipment.DoesNotExist:
            return Response({'error': 'Tracking number not found'}, status=status.HTTP_404_NOT_FOUND)
