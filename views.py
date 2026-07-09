from django.shortcuts import render, HttpResponse, redirect
from django.http import JsonResponse
from .models import CustomUser
from rest_framework_simplejwt.tokens import AccessToken


import json
from home.models import Category
from home.models import Product
from home.models import Cart
from home.models import Order, OrderItems
from django.contrib.auth.models import User
from django.views.decorators.cache import never_cache


# Create your views here.


def index(request):
    # return HttpResponse("This is home Page")
    return render(request, 'index.html')


def about(request):
    return render(request, 'about.html')


def register(request):
    return render(request, 'userregister.html')


def services(request):
    return HttpResponse("This Is Services")


def clothing(request):
    return render(request, 'clothing.html', {"category_id": request.GET.get("category_id")})


# def jewelery(request):
   # return render(request, 'jewelery.html')


def contact(request):
    return render(request, 'contact.html')


# User Login and appropriate validation:

def login(request):

    return render(request, 'role.html')


def profileview(request):

    return render(request, 'profile.html')


def adminlogin(request):
    return render(request, 'admindash.html')


def index(request):

    return render(request, 'index.html')
# Displaying Home Page After Succesfull login:


def home(request):
    return render(request, 'index.html')


def admin_product(request):
    return render(request, 'adminproduct.html')


def adminorder(request):
    return render(request, 'adminorder.html')


def admincat(request):
    return render(request, 'admincat.html')


def adminuser(request):
    return render(request, 'adminuser.html')


def admincupons(request):
    return render(request, 'admincupon.html')


def adminreviews(request):
    return render(request, 'adminreviews.html')


def admindash(request):
    return render(request, 'admindash.html')
# Inserting data inside cart  on click of button:


# Displayin Particular cart data to particular user by filtering queryset with help of uid that is stored inside session:
@never_cache
def cartview(request):
    return render(request, 'cart.html')


def orderview(request):
    return render(request, 'orderfetch.html')
# Order Module Rendering to Order.html which will allow to do changes and in quantity of products:


def order(request):
    token = request.GET.get('token')

    if not token:
        return redirect('/login')

    try:
        decoded = AccessToken(token)
        user_id = decoded['user_id']   # ✅ correct key
    except Exception:
        return redirect('/login')

    user1 = User.objects.get(id=user_id)
    user = CustomUser.objects.get(username=user1.username)

    cart_items = Cart.objects.filter(uid__uid=user.uid)

    total = sum(item.pid.price * item.quantity for item in cart_items)

    context = {
        "userid": user,
        "productid": cart_items,
        "order_city": user.city,
        "order_state": user.state,
        "order_address": user.city,
        "total": total
    }

    return render(request, 'order.html', context)
# Rendering To Search Result Page:


def search_result(request):
    context = {
        "search": request.GET.get("search1")
    }
    return render(request, 'search_result.html', context)


def product_detail(request):
    return render(request, 'product_detail.html', {"pid": request.GET.get("pid")})


def wishlistview(request):
    return render(request, 'wishlist.html')
