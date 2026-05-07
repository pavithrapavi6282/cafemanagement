from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import MenuItem, Order, OrderItem, Register


@admin.register(Register)
class RegisterAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Cafe profile", {"fields": ("name", "age")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Cafe profile", {"fields": ("name", "age")}),
    )
    list_display = ("username", "name", "email", "is_staff", "is_active")


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "item", "food_type", "price")
    list_filter = ("food_type", "item")
    search_fields = ("name", "item")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "category", "food_type", "price")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "total", "payment_status", "created_at")
    list_filter = ("payment_status", "created_at")
    search_fields = ("customer_name", "phone")
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product_name", "category", "food_type", "price")
