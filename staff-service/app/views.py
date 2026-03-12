from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Staff
from .serializers import StaffSerializer
import requests

BOOK_SERVICE_URL = "http://book-service:8000"

class StaffListCreate(APIView):
    def get(self, request):
        staff = Staff.objects.all()
        serializer = StaffSerializer(staff, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StaffSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class StaffManageBooks(APIView):
    """Staff can manage books via book-service"""
    def get(self, request):
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            return Response(r.json())
        except requests.exceptions.RequestException as e:
            return Response({"error": f"Book service unavailable: {e}"}, status=503)

    def post(self, request):
        try:
            r = requests.post(f"{BOOK_SERVICE_URL}/books/", json=request.data, timeout=5)
            return Response(r.json(), status=r.status_code)
        except requests.exceptions.RequestException as e:
            return Response({"error": f"Book service unavailable: {e}"}, status=503)
