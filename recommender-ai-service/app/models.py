from django.db import models


class Recommendation(models.Model):
    """Recommendation model tracking AI recommendations"""
    customer_id = models.IntegerField()
    book_id = models.IntegerField()
    score = models.FloatField()  # Recommendation score (0.0 - 1.0)
    reason = models.CharField(max_length=200, blank=True, null=True)
    clicked = models.BooleanField(default=False)
    purchased = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['customer_id', 'book_id']
        ordering = ['-score']

    def __str__(self):
        return f"Recommendation: Book {self.book_id} for Customer {self.customer_id} (score: {self.score})"


class UserPreference(models.Model):
    """User preference model for AI learning"""
    customer_id = models.IntegerField(unique=True)
    preferred_categories = models.JSONField(default=list)  # List of category IDs
    preferred_authors = models.JSONField(default=list)  # List of author names
    price_range_min = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_range_max = models.DecimalField(max_digits=10, decimal_places=2, default=1000)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Preferences for Customer {self.customer_id}"
