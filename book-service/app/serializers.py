from rest_framework import serializers
from .models import Book

class BookSerializer(serializers.ModelSerializer):
    # Use CharField instead of URLField to accept any image URL format
    # (avoids Django's strict URLValidator rejecting CDN / Google Images links)
    image_url = serializers.CharField(
        max_length=500, allow_blank=True, allow_null=True, required=False
    )

    class Meta:
        model = Book
        fields = '__all__'
