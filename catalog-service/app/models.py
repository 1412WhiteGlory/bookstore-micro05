from django.db import models


class Category(models.Model):
    """Category model for book classification"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    parent_category = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class BookCatalog(models.Model):
    """Book catalog mapping books to categories"""
    book_id = models.IntegerField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='books')
    is_featured = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['book_id', 'category']

    def __str__(self):
        return f"Book {self.book_id} in {self.category.name}"
