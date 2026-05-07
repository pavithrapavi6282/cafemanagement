from django.contrib.auth.models import AbstractUser
from django.db import models


class Register(AbstractUser):
    name = models.CharField(max_length=100, default="", blank=True)
    age = models.IntegerField(default=0)

    def __str__(self):
        return self.name or self.username


class MenuItem(models.Model):
    FOOD_TYPE_CHOICES = [
        ("veg", "Veg"),
        ("non_veg", "Non-Veg"),
    ]

    name = models.CharField(max_length=30)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    item = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    food_type = models.CharField(max_length=10, choices=FOOD_TYPE_CHOICES, default="veg")
    image = models.FileField(upload_to="menu_items/", blank=True, null=True)

    class Meta:
        db_table = "paz_prodectmenu"
        verbose_name = "Product"
        verbose_name_plural = "Products"

    def __str__(self):
        return self.name


class Order(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ("paid", "Paid"),
    ]

    user = models.ForeignKey(
        Register,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True)
    total = models.DecimalField(max_digits=8, decimal_places=2)
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="paid",
    )
    card_last4 = models.CharField(max_length=4, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        MenuItem,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    product_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    food_type = models.CharField(max_length=20)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return self.product_name
