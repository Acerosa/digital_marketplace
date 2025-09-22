from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
# Create your models here.
class Product(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    file = models.FileField(upload_to='uploads')
    total_sales_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_sales = models.IntegerField(default=0)
    
    
    def __str__(self):
        return self.name
    
    def record_sale(self, amount):
        """Increment sales counters for this product."""
        self.total_sales_amount = self.total_sales_amount + amount
        self.total_sales = self.total_sales + 1
        self.save(update_fields=['total_sales_amount', 'total_sales'])
    
class OrderDetail(models.Model):
    customer_email = models.EmailField()
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    stripe_payment_intent = models.CharField(max_length=200)
    has_paid = models.BooleanField(default=False)
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now_add=True)

    def mark_paid(self):
        """Mark the order as paid."""
        if not self.has_paid:
            self.has_paid = True
            self.save(update_fields=['has_paid'])