from django.db import models


class Review(models.Model):
    """Review model for book ratings and comments"""
    customer_id = models.IntegerField()
    book_id = models.IntegerField()
    rating = models.IntegerField()  # 1-5 stars
    comment = models.TextField(blank=True, null=True)
    helpful_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['customer_id', 'book_id']  # One review per customer per book

    def __str__(self):
        return f"Review by Customer {self.customer_id} for Book {self.book_id} - {self.rating} stars"
