from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Payment
from .serializers import PaymentSerializer
import random
import string


class PaymentListCreate(APIView):
    """
    GET: List all payments
    POST: Create a new payment (process payment for an order)
    """
    def get(self, request):
        payments = Payment.objects.all()
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            # Simulate payment processing
            payment = serializer.save()
            
            # Generate transaction ID
            payment.transaction_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
            
            # Simulate payment success (90% success rate)
            if random.random() < 0.9:
                payment.status = 'completed'
            else:
                payment.status = 'failed'
            
            payment.save()
            
            return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PaymentDetail(APIView):
    """
    GET: Retrieve payment by ID
    """
    def get(self, request, pk):
        try:
            payment = Payment.objects.get(pk=pk)
            serializer = PaymentSerializer(payment)
            return Response(serializer.data)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)


class PaymentByOrder(APIView):
    """
    GET: Retrieve payments by order_id
    """
    def get(self, request, order_id):
        payments = Payment.objects.filter(order_id=order_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
