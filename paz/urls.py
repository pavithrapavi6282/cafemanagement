from django.urls import path
from .import views

urlpatterns=[
    path('',views.home, name='home'),
    path('signin',views.signin , name='signin'),
    path('signout',views.signout, name='signout'),
    path('signup',views.siginup, name='signup'),
    path('paymentpage',views.payment, name='paymentpage'),
    path('ordersuccess',views.ordersuccess, name='ordersuccess'),
    path('menu',views.menu, name='menu'),
    path('cart',views.cart, name='cart'),
    path('addtocart/<int:product_id>',views.addtocart, name='addtocart'),
    path('removefromcart/<int:product_id>',views.removefromcart, name='removefromcart'),
    path('contactpage',views.contactpage, name='contactpage'),
    path('dashboard',views.dashboard, name='dashboard'),
    path('orders',views.orders, name='orders'),
    path('addproduct',views.addproduct, name='addproduct'),
    path('editproduct/<int:product_id>',views.editproduct, name='editproduct'),
    path('deleteproduct/<int:product_id>',views.deleteproduct, name='deleteproduct'),
]
