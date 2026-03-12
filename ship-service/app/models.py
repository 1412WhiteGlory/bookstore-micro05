from django.db import models


class Shipment(models.Model):
    """Shipment model for order deliveries"""
    order_id = models.IntegerField()
    customer_name = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    status = models.CharField(max_length=20, default='pending')  # pending, in_transit, delivered, cancelled
    tracking_number = models.CharField(max_length=50, blank=True, null=True)
    carrier = models.CharField(max_length=50, default='Standard Shipping')
    estimated_delivery = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Shipment {self.tracking_number} for Order {self.order_id} - {self.status}"
