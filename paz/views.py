from decimal import Decimal

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MenuItemForm, PaymentForm, RegisterForm
from .models import MenuItem, Order, OrderItem


def staff_required(view_func):
    return login_required(user_passes_test(lambda user: user.is_staff)(view_func))


def _cart_ids(request):
    return [int(item_id) for item_id in request.session.get("cart", [])]


def _cart_items(request):
    ids = _cart_ids(request)
    items_by_id = MenuItem.objects.in_bulk(ids)
    return [items_by_id[item_id] for item_id in ids if item_id in items_by_id]


def _cart_total(items):
    return sum((item.price for item in items), Decimal("0.00"))


def home(request):
    featured_items = MenuItem.objects.exclude(image="")[:6]
    return render(request, "home.html", {"featured_items": featured_items})


def siginup(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "siginup.html", {"form": form})


def signin(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "loginpage.html", {"form": form})


def signout(request):
    logout(request)
    return redirect("home")


def menu(request):
    veg_items = MenuItem.objects.filter(food_type="veg")
    non_veg_items = MenuItem.objects.filter(food_type="non_veg")
    return render(
        request,
        "menu.html",
        {"veg_items": veg_items, "non_veg_items": non_veg_items},
    )


@login_required
def addtocart(request, product_id):
    get_object_or_404(MenuItem, pk=product_id)
    cart = request.session.get("cart", [])
    cart.append(product_id)
    request.session["cart"] = cart
    request.session.modified = True
    return redirect("cart")


@login_required
def removefromcart(request, product_id):
    cart = request.session.get("cart", [])
    for item_id in (product_id, str(product_id)):
        try:
            cart.remove(item_id)
            break
        except ValueError:
            continue
    request.session["cart"] = cart
    request.session.modified = True
    return redirect("cart")


@login_required
def cart(request):
    cart_items = _cart_items(request)
    return render(
        request,
        "cart.html",
        {"cart_items": cart_items, "total": _cart_total(cart_items)},
    )


@login_required
def payment(request):
    cart_items = _cart_items(request)
    if not cart_items:
        return redirect("cart")

    total = _cart_total(cart_items)
    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                customer_name=form.cleaned_data["customer_name"],
                phone=form.cleaned_data["phone"],
                total=total,
                payment_status="paid",
                card_last4=form.cleaned_data["card_number"][-4:],
            )
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item,
                    product_name=item.name,
                    category=item.item,
                    food_type=item.get_food_type_display(),
                    price=item.price,
                )
            request.session["cart"] = []
            request.session["last_order_id"] = order.id
            request.session.modified = True
            return redirect("ordersuccess")
    else:
        initial = {"customer_name": request.user.name or request.user.username}
        form = PaymentForm(initial=initial)

    return render(
        request,
        "paymentpage.html",
        {"form": form, "cart_items": cart_items, "total": total},
    )


@login_required
def ordersuccess(request):
    order = None
    order_id = request.session.get("last_order_id")
    if order_id:
        order = Order.objects.filter(pk=order_id).prefetch_related("items").first()
    return render(request, "ordersuccess.html", {"order": order})


def contactpage(request):
    return render(request, "contactpage.html")


@staff_required
def dashboard(request):
    products = MenuItem.objects.all()
    recent_orders = Order.objects.prefetch_related("items")[:5]
    return render(
        request,
        "dashboard.html",
        {
            "products": products,
            "veg_count": products.filter(food_type="veg").count(),
            "non_veg_count": products.filter(food_type="non_veg").count(),
            "order_count": Order.objects.count(),
            "recent_orders": recent_orders,
        },
    )


@staff_required
def orders(request):
    paid_orders = Order.objects.prefetch_related("items").all()
    return render(request, "orders.html", {"orders": paid_orders})


@staff_required
def addproduct(request):
    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = MenuItemForm()
    return render(request, "addproduct.html", {"form": form})


@staff_required
def editproduct(request, product_id):
    product = get_object_or_404(MenuItem, pk=product_id)
    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = MenuItemForm(instance=product)
    return render(request, "addproduct.html", {"form": form, "product": product})


@staff_required
def deleteproduct(request, product_id):
    product = get_object_or_404(MenuItem, pk=product_id)
    if request.method == "POST":
        product.delete()
        return redirect("dashboard")
    return render(request, "deleteproduct.html", {"product": product})
