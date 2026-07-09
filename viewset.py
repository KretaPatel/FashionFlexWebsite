import json
import requests
from datetime import date, timedelta, timezone
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import ProductSerializer, CartSerializer, OrderSerializer, OrderItemSerializer, ReviewSerializer, CuponSerializer, UsedCuponSerializer, WishlistSerializer, WishlistReadSerializer, OrderItemReadSerializer, CategorySerializer
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.decorators import authentication_classes
from django.utils import timezone
from datetime import date, timedelta
from django.contrib.auth.models import User
from django.shortcuts import render
from home.models import Category, CustomUser
from home.models import Product
from home.models import Cart
from home.models import Order, OrderItems, Review, Cupon, UsedCupon, Wishlist, Category
from django.db.models import Min, Max, Sum, Count, Avg, Q
from django.db.models.functions import TruncMonth
from django.db import transaction
from .recommender import hybrid_recommend
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password


@api_view(['POST'])
def admin_login_api(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user is not None:

        if user.is_staff or user.is_superuser:
            refresh = RefreshToken.for_user(user)
            print("Admin Login Successful:", user.username)  # Debug print

            return Response({
                'message': 'Admin login successful',
                'admin_access_token': str(refresh.access_token),
                'admin_refresh_token': str(refresh),
            })
        else:
            return Response({
                'error': 'You are not authorized as admin'
            }, status=status.HTTP_403_FORBIDDEN)


@api_view(['POST'])
def user_regis(request):
    if request.method == "POST":
        data = request.data
        name = data.get('name')
        email = data.get('email')
        username = data.get('username')
        password = data.get('password')
        city = data.get('city')
        state = data.get('state')
        phone = data.get('phone')

        if User.objects.filter(username=username).exists() or CustomUser.objects.filter(email=email).exists():
            return Response({'error': 'Username or email already exists'}, status=status.HTTP_400_BAD_REQUEST)

        user1 = CustomUser(name=name, email=email,
                           username=username, password=make_password(password), phone=phone, city=city, state=state)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        user.save()
        user1.save()
        return Response({'message': 'User registered successfully'})
    else:
        return Response({'error': 'Invalid data'}, status=status.HTTP_400_BAD_REQUEST)


#
# User Login and appropriate validation:
@api_view(['POST'])
def login_api(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user is not None:
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Login successful',
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
        })
    else:
        return Response({
            'error': 'Invalid credentials,Register First'
        }, status=status.HTTP_401_UNAUTHORIZED)
# Working With Google APIS:

# def get_let_lng(city):
#     url = "https://maps.google.com/maps/api/geocode/json"
#     params = {
#         "address": f"{city},gujarat,india",
#         "key": 'AIzaSyAPJUhGxx_lQEZza4JMTk8BTMOYHAj1GiQ'
#     }

#     res = requests.get(url=url, params=params).json()

#     if res["status"] == "OK":
#         loc = ["results"][0]["geometry"]["location"]

#         return loc["lat"], loc["lng"]


# def get_distance(dest_let, dest_lng):
#     url = "https://maps.google.com/maps/api/distancematrix/json"

#     warehouse_let = 21.170240
#     warehouse_lng = 72.831062

#     params = {
#         "origins": f"{warehouse_let},{warehouse_lng}",
#         "destinations": f"{dest_let},{dest_lng}",
#         "mode": "driving",
#         "key": 'AIzaSyCcVvtz68C-isctUlcUGpV2P3ADE0GfLto'
#     }

#     res = requests.get(url=url, params=params).json()

#     element = res["rows"][0]["elements"][0]

#     distance = element["distance"]["value"]

#     return distance


# def delivery_time(distance):

#     if distance <= 50:
#         day = 1
#         return day

#     elif distance <= 200:
#         day = 2
#         return day

#     elif distance <= 500:
#         day = 3
#         return day
#     else:
#         day = 5
#         return day


# categoery API
@api_view(['GET'])
@permission_classes([AllowAny])
def category_api(request):
    data = Category.objects.all()
    serializer = CategorySerializer(data, many=True)
    return Response(serializer.data)

# Counting delivery time As per city and state:


def days(city, state):

    if city == "surat":
        day = 1
        return day

    elif state == "gujarat":
        day = 5
        return day
    else:
        day = 7
        return day


# @api_view(['GET'])
# @permission_classes([AllowAny])
# def category_filter_api(request):
#     category_id = request.GET.get("category_id")

#     product = Product.objects.filter(cid=category_id)

#     data = {
#         "types": product.values_list("type", flat=True).distinct(),
#         "sizes": product.exclude(size__isnull=True).values_list("size", flat=True).distinct(),
#         "genders": product.exclude(gender__isnull=True).values_list("gender", flat=True).distinct()
#     }

#     return Response(data)
# # Clothing API:


# @api_view(['GET'])
# @permission_classes([AllowAny])
# def clothing_api(request):
#     gender = request.GET.get("gender")
#     size = request.GET.get("size")
#     type = request.GET.get("type")
#     min_price = request.GET.get("min_price")
#     max_price = request.GET.get("max_price")
#     cat_id = request.GET.get("category_id")

#     obj = Product.objects.filter(cid=cat_id)

#     if gender:
#         obj = obj.filter(gender=gender)
#     if size:
#         obj = obj.filter(size=size)
#     if type:
#         obj = obj.filter(type=type)
#     if min_price:
#         obj = obj.filter(price__gte=int(min_price))
#     if max_price:
#         obj = obj.filter(price__lte=int(max_price))

#     serializer = ProductSerializer(obj, many=True)
#     return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def category_filter_api(request):
    category_id = request.GET.get("category_id")
    products = Product.objects.filter(cid=category_id)

    # Flatten ArrayFields to get distinct values
    all_sizes = set()
    all_colors = set()
    for p in products:
        all_sizes.update(p.sizes or [])
        all_colors.update(p.colors or [])

    data = {
        "types": list(products.values_list("type", flat=True).distinct()),
        "sizes": sorted(list(all_sizes)),
        "colors": sorted(list(all_colors)),
        "genders": list(
            products.exclude(gender__isnull=True)
                    .exclude(gender="")
                    .values_list("gender", flat=True)
                    .distinct()
        ),
    }
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def clothing_api(request):
    gender = request.GET.get("gender")
    size = request.GET.get("size")       # single value, e.g. "M"
    color = request.GET.get("color")      # single value, e.g. "Red"
    type_ = request.GET.get("type")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    cat_id = request.GET.get("category_id")

    obj = Product.objects.filter(cid=cat_id)

    if gender:
        obj = obj.filter(gender=gender)
    if size:
        obj = obj.filter(sizes__contains=[size])   # ArrayField lookup
    if color:
        obj = obj.filter(colors__contains=[color])  # ArrayField lookup
    if type_:
        obj = obj.filter(type=type_)
    if min_price:
        obj = obj.filter(price__gte=int(min_price))
    if max_price:
        obj = obj.filter(price__lte=int(max_price))

    serializer = ProductSerializer(obj, many=True)
    return Response(serializer.data)
# Jewelery API:


# @api_view(['GET'])
# @permission_classes([AllowAny])
# def jewelery_api(request):

#     material = request.GET.get("materialtype")
#     type = request.GET.get("type")
    # min_price = request.GET.get("min_price")
    # max_price = request.GET.get("max_price")

    # obj = Product.objects.filter(cid=2)

    # if material:
    #     obj = obj.filter(type=material)

    # if type:
    #     obj = obj.filter(pname=type)

    # if min_price:
    #     obj = obj.filter(price__gte=int(min_price))

    # if max_price:
    #     obj = obj.filter(price__lte=int(max_price))
    # serializer = ProductSerializer(obj, many=True)
    # return Response(serializer.data)
@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cart(request):
    data = request.data
    id = data.get("id")
    color = data.get("color")
    size = data.get("size")

    user = CustomUser.objects.get(username=request.user.username)

    try:
        product = Product.objects.get(pid=id)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)

    if product.quantity < 1:
        return Response({"error": "Product out of stock"}, status=400)

    exists = Cart.objects.filter(
        uid=user, pid=product, color=color, size=size).first()

    if exists:
        if exists.quantity+1 > product.quantity:
            return Response({"error": "Cannot add more items than available in stock"}, status=400)
        exists.quantity += 1
        exists.save()
    else:
        Cart.objects.create(uid=user, pid=product, color=color, size=size)

    return Response({"success": "Added To Cart"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cart_api(request):
    try:
        user = CustomUser.objects.get(username=request.user.username)
    except CustomUser.DoesNotExist:
        return Response({"error": "User does not exist"}, status=404)

    data = Cart.objects.filter(uid=user)
    serializer = CartSerializer(data, many=True)
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cart_remove(request):
    try:
        user = CustomUser.objects.get(username=request.user.username)
    except CustomUser.DoesNotExist:
        return Response({"error": "User does not exist"}, status=404)

    pid = request.data.get('pid')
    color = request.data.get('color')
    size = request.data.get('size')

    try:
        obj = Cart.objects.get(uid=user, pid__pid=pid, color=color, size=size)
        obj.delete()
        return Response({"success": "Item removed from cart"})
    except Cart.DoesNotExist:
        return Response({"error": "Item not found in cart"}, status=404)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def decrease(request):
    user = CustomUser.objects.filter(username=request.user.username).first()
    data = request.data

    pid = data.get('pid')
    quan = data.get('quan')
    color = data.get('color')
    size = data.get('size')

    if pid is None or quan is None:
        return Response({'error': 'pid or quan missing'}, status=400)

    try:
        obj = Cart.objects.get(uid=user, pid__pid=pid, color=color, size=size)
    except Cart.DoesNotExist:
        return Response({'error': 'Item not found'}, status=404)

    new_qty = int(quan) - 1
    if new_qty >= 1:
        obj.quantity = new_qty
        obj.save()
        return Response(CartSerializer(obj).data)
    else:
        obj.delete()
        return Response({'message': 'Item removed from cart'})


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def increase(request):
    user = CustomUser.objects.get(username=request.user.username)
    data = request.data

    pid = data.get('pid')
    quan = data.get('quan')
    color = data.get('color')
    size = data.get('size')

    product = Product.objects.filter(pid=pid).first()

    if pid is None or quan is None:
        return Response({'error': 'pid or quan missing'}, status=400)

    try:
        obj = Cart.objects.get(uid=user, pid__pid=pid, color=color, size=size)
    except Cart.DoesNotExist:
        return Response({'error': 'Item not found'}, status=404)
    if obj.quantity+1 > product.quantity:
        return Response({"error": "Cannot add more items than available in stock"}, status=400)

    obj.quantity = int(quan) + 1
    obj.save()
    return Response(CartSerializer(obj).data)
# API to Insert in order and orderitems:


@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def order_api(request):

    uid = request.user
    if not uid:
        return Response({"error": "User not logged in"}, status=401)

    user = CustomUser.objects.filter(username=uid.username).first()
    if not user:
        return Response({"error": "User does not exist"}, status=404)
    else:
        data = request.data

        delivery_date = date.today() + timedelta(days=5)

        order_data = {
            "userid": user.uid,
            "cupon_code": data.get("cupon_id"),
            "order_address": data.get("order_address"),
            "order_city": data.get("order_city"),
            "order_state": data.get("order_state"),
            "order_pincode": data.get("order_pincode"),
            "order_status": "pending",
            "order_payment": "pending",
            "total_bill": int(float(data.get("total_bill"))),
            "delivery_date": delivery_date
        }

        order_serializer = OrderSerializer(data=order_data)
        order_serializer.is_valid(raise_exception=True)
        order = order_serializer.save()

        product_ids = request.data.getlist("product_ids")
        quantities = request.data.getlist("quantities")
        order = order_serializer.instance
        order_id = order.orderid
        order_items = []

        for pid, qty in zip(product_ids, quantities):
            product = Product.objects.get(pid=pid)
            qty = int(qty)
            product.quantity = product.quantity - qty
            product.save()
            order_items.append({
                "orderid": order.orderid,
                "productid": product.pid,
                "product_price": product.price,
                "product_quantity": qty,
                "subtotal": qty * product.price,
                'color': Cart.objects.filter(uid=user, pid=product).values_list('color', flat=True).first(),
                'size': Cart.objects.filter(uid=user, pid=product).values_list('size', flat=True).first()
            })

        item_serializer = OrderItemSerializer(data=order_items, many=True)
        item_serializer.is_valid(raise_exception=True)
        item_serializer.save()

        subject = f"New Order Placed - Order #{order.orderid}"

        message = f"""
        A new order has been placed.

        Order ID: {order.orderid}
        User: {user.username}
        Total Amount: ₹{order.total_bill}
        Delivery Date: {order.delivery_date}
        Delivery Address: {order.order_address}, {order.order_city}, {order.order_state} - {order.order_pincode}
        Please check admin panel for details.
        """

        admin_email = settings.EMAIL_HOST_USER
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [admin_email],
            fail_silently=False,
        )

        Cart.objects.filter(uid=user).delete()

        return Response({
            "success": True,
            "order_id": order.orderid,
            "total": order.total_bill
        })

# Fetch The order of User:


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def orderfetch_api(request):
    a = request.user

    try:
        user = CustomUser.objects.filter(username=a.username).first()
    except CustomUser.DoesNotExist:
        return Response({"error": "User Does Not Exits..."})

    data = Order.objects.filter(userid=user)

    serializer1 = OrderSerializer(data, many=True)

    data2 = OrderItems.objects.filter(orderid__in=data)
    serializer2 = OrderItemReadSerializer(data2, many=True)

    data3 = Review.objects.filter(order_item_id__in=data2)
    serializer3 = ReviewSerializer(data3, many=True)

    return Response({"orders": serializer1.data,
                     "orderitems": serializer2.data,
                     "reviews": serializer3.data})


# Insert In Review Model


@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def review_api(request):

    a = request.user

    user = CustomUser.objects.get(username=a.username)
    data = request.data

    review_data = {
        "userid": user.uid,
        "order_item_id": data.get("order_item_id"),
        "orderid": data.get("orderid"),
        "review_text": data.get("review_text"),
        "productid": data.get("productid"),
        "star": data.get("star")
    }

    review_serializer = ReviewSerializer(data=review_data)

    if review_serializer.is_valid():
        review_serializer.save()

    return Response({"review": review_serializer.data})


# To search Product:

@api_view(['GET'])
@permission_classes([AllowAny])
def search_api(request):
    search = request.GET.get('search', '').strip()

    if not search:
        return Response({"products": []})

    products = Product.objects.filter(
        Q(pname__icontains=search) |
        Q(description__icontains=search) |
        Q(cid__cname__icontains=search)
    ).distinct()

    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


# Product Data API:

@api_view(['GET'])
@permission_classes([AllowAny])
def product_api(request):

    pid = request.GET.get("pid")

    product = Product.objects.filter(pid=pid)

    serializer = ProductSerializer(product, many=True)
    return Response(serializer.data)


# Validate Cupon API:


@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def validate_coupon_api(request):

    cupon_code = request.data.get("code")
    bill = request.data.get("bill")
    uid = request.user

    if not uid:
        return Response({"error": "User not logged in"}, status=401)

    if not cupon_code or not bill:
        return Response({"error": "Coupon code and bill are required"}, status=400)

    try:
        bill = float(bill)
    except ValueError:
        return Response({"error": "Invalid bill amount"}, status=400)

    try:
        user = CustomUser.objects.get(username=uid.username)
    except CustomUser.DoesNotExist:
        return Response({"error": "User does not exist"}, status=404)

    try:
        cupon = Cupon.objects.get(
            cupon_code=cupon_code,
            active=True,
            valid_from__lte=date.today(),
            valid_to__gte=date.today()
        )
    except Cupon.DoesNotExist:
        return Response({
            "valid": False,
            "message": "Invalid or expired coupon",
            "total": bill
        }, status=400)

    if UsedCupon.objects.filter(userid=user, cupon_code=cupon).exists():
        return Response({
            "valid": False,
            "message": "Coupon already used by this user",
            "total": bill
        }, status=400)

    discount_amount = (bill * cupon.discount_percentage) / 100
    total = bill - discount_amount

    try:
        with transaction.atomic():
            UsedCupon.objects.create(
                userid=user,
                cupon_code=cupon
            )
    except Exception:
        return Response({
            "error": "Failed to apply coupon"
        }, status=500)

    serializer = CuponSerializer(cupon)

    return Response({
        "valid": True,
        "cupon": serializer.data,
        "discount": cupon.discount_percentage,
        "total": round(total, 2)
    })


@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def wishlist(request):
    if request.method == 'POST':
        a = request.user
        try:
            user = CustomUser.objects.filter(username=a.username).first()
        except CustomUser.DoesNotExist:
            return Response({"error": "User does not exist"}, status=404)

        data = request.data
        product_id = data.get("id")

        try:
            product = Product.objects.filter(pid=product_id).first()
        except Product.DoesNotExist:
            return Response({"error": "Product does not exist"}, status=404)

        exists = Wishlist.objects.filter(
            userid=user, productid=product).first()
        if exists:
            return Response({"message": "Product already in wishlist"})
        else:

            data = {
                "userid": user.uid,
                "productid": product.pid
            }

            wishlist_serializer = WishlistSerializer(data=data)
            if wishlist_serializer.is_valid():
                wishlist_serializer.save()
                return Response({"message": "Product added to wishlist"})
            else:
                return Response({"error": "Failed to add product to wishlist"})

    if request.method == 'DELETE':

        a = request.user

        if not a:
            return Response("User Not Logged In")
        else:
            try:
                user = CustomUser.objects.filter(username=a.username).first()

                if not user:
                    return Response("User Does Not Exixts")
                else:
                    obj = Wishlist.objects.filter(
                        userid=user, productid=request.data.get("id"))

                    obj.delete()
                    return Response({"message": "Product removed from wishlist"})
            except Wishlist.DoesNotExist:
                return Response({"error": "Product does not exist in Wishlist"}, status=404)

    else:
        a = request.user

        try:
            user = CustomUser.objects.filter(username=a.username).first()
        except CustomUser.DoesNotExist:
            return Response({"error": "User does not exist"}, status=404)

        data = Wishlist.objects.filter(userid=user)

        serializer = WishlistReadSerializer(data, many=True)

        return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def recommendation_api(request):

    pid = request.GET.get("pid")   # product id from frontend

    try:
        if pid:
            pid = int(pid)
            result = hybrid_recommend(pid=pid, top_n=8)
        else:
            result = hybrid_recommend(pid=pid, top_n=8)

        return Response(result.to_dict(orient='records'))

    except Exception as e:
        return Response({"error": str(e)})


@api_view(['POST'])
def user_logout(request):

    refresh_token = request.data.get("refresh")
    if not refresh_token:
        return Response({"error": "Refresh token missing"}, status=400)

    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"message": "Logged out successfully"})
    except Exception as e:
        print("Logout error:", str(e))
        return Response({"error": "Invalid or expired token"}, status=400)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile(request):
    a = request.user
    if request.method == 'GET':
        try:
            user = CustomUser.objects.filter(username=a.username).first()
            if user:
                data = {
                    "name": user.name,
                    "email": user.email,
                    "username": user.username,
                    "phone": user.phone,
                    "city": user.city,
                    "state": user.state
                }
                return Response(data)
            else:
                return Response({"error": "User does not exist"}, status=404)
        except CustomUser.DoesNotExist:
            return Response({"error": "User does not exist"}, status=404)
    else:
        try:
            user = CustomUser.objects.filter(username=a.username).first()
            if user:
                user.name = request.data.get("name", user.name)
                user.email = request.data.get("email", user.email)
                user.phone = request.data.get("phone", user.phone)
                user.city = request.data.get("city", user.city)
                user.state = request.data.get("state", user.state)
                user.save()
                return Response({"message": "Profile updated successfully"})
            else:
                return Response({"error": "User does not exist"}, status=404)
        except CustomUser.DoesNotExist:
            return Response({"error": "User does not exist"}, status=404)

    # Admin Side:


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def adminproduct_api(request):

    cat_id = request.GET.get("category_id")

    if cat_id:

        obj = Product.objects.filter(cid=cat_id)
    else:
        obj = Product.objects.all()

    serializer = ProductSerializer(obj, many=True)
    return Response(serializer.data)


@csrf_exempt
@api_view(['GET', 'DELETE'])
@permission_classes([IsAuthenticated])
def product_delete(request):
    pid = request.GET.get("deletePid")

    product = Product.objects.filter(pid=pid).first()

    if product:
        product.delete()
        return Response({"message": "Product deleted successfully"})

    else:
        return Response({"error": "Product not found"}, status=404)


@csrf_exempt
@api_view(['GET', 'PUT', 'PATCH', 'POST'])
@permission_classes([IsAuthenticated])
def product_update(request):
    pid = request.GET.get("updateId")

    if request.method == 'POST' and not pid:

        sizes = request.data.get("sizes", [])
        colors = request.data.get("colors", [])

        # convert JSON string → list
        if isinstance(sizes, str):
            try:
                sizes = json.loads(sizes)
            except:
                sizes = [s.strip() for s in sizes.split(",") if s.strip()]

        if isinstance(colors, str):
            try:
                colors = json.loads(colors)
            except:
                colors = [c.strip() for c in colors.split(",") if c.strip()]
        pname = request.data.get("pname")
        price = request.data.get("price")
        description = request.data.get("description")
        category_id = request.data.get("cid")

        pimage1 = request.data.get("pimage1")
        pimage2 = request.data.get("pimage2") or None
        pimage3 = request.data.get("pimage3") or None
        gender = request.data.get("gender")
        type = request.data.get("type")
        quantity = request.data.get("quantity")

        data = {
            "pname": pname,
            "price": price,
            "description": description,
            "pimage1": pimage1,
            "pimage2": pimage2 or None,
            "pimage3": pimage3 or None,
            "gender": gender,
            "sizes": sizes,
            "colors": colors,
            "type": type,
            "quantity": quantity,
            "cid": category_id
        }

        serializer = ProductSerializer(data=data)
        if serializer.is_valid():
            serializer.save()

            return Response({"message": "Product Added successfully"})
        else:
            return Response({"error": "Failed to add product", "details": serializer.errors}, status=400)

    else:
        product = Product.objects.filter(pid=pid).first()
        if product:
            sizes = request.data.get("sizes", product.sizes)
            colors = request.data.get("colors", product.colors)

            if isinstance(sizes, str):
                sizes = [s.strip() for s in sizes.split(",") if s.strip()]

            if isinstance(colors, str):
                colors = [c.strip() for c in colors.split(",") if c.strip()]
            product.pname = request.data.get("pname", product.pname)
            product.price = request.data.get("price", product.price)
            product.description = request.data.get(
                "description", product.description)
            category_id = request.data.get("cid")
            if category_id:
                category = Category.objects.filter(cid=category_id).first()
                if category:
                    product.cid = category
            product.colors = colors
            product.sizes = sizes
            product.pimage1 = request.data.get("pimage1", product.pimage1)
            product.pimage2 = request.data.get("pimage2", product.pimage2)
            product.pimage3 = request.data.get("pimage3", product.pimage3)
            product.gender = request.data.get("gender", product.gender)
            product.type = request.data.get("type", product.type)
            product.quantity = request.data.get("quantity", product.quantity)

            product.save()
            return Response({"message": "Product updated successfully"})

        else:
            return Response({"error": "Product not found"}, status=404)


@csrf_exempt
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def orders(request):

    if request.method == 'GET':
        orders = Order.objects.all()

        serializer = OrderSerializer(orders, many=True)

        data2 = OrderItems.objects.filter(orderid__in=orders)
        serializer2 = OrderItemReadSerializer(data2, many=True)
        return Response({
            "orders": serializer.data,
            "order_items": serializer2.data
        })

    else:
        if request.method == 'PUT' or request.method == 'PATCH':
            orderid = request.GET.get("orderid")
            order = Order.objects.filter(orderid=orderid).first()

            if order:
                order.order_status = request.data.get(
                    "order_status", order.order_status)
                order.order_payment = request.data.get(
                    "order_payment", order.order_payment)
                order.save()
                return Response({"message": "Order updated successfully"})
            else:
                return Response({"error": "Order not found"}, status=404)


@csrf_exempt
@api_view(['GET', 'PUT', 'PATCH', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def categories(request):

    if request.method == 'GET':
        orders = Category.objects.all()

        serializer = CategorySerializer(orders, many=True)

        return Response({
            "categories": serializer.data,
        })

    else:
        if request.method == 'PUT' or request.method == 'PATCH':
            cid = request.GET.get("cid")
            cat = Category.objects.filter(cid=cid).first()

            if cat:
                cat.cname = request.data.get("cname", cat.cname)
                cat.save()

                return Response({"message": "Order updated successfully"})
            else:
                return Response({"error": "Order not found"}, status=404)
        if request.method == 'POST':
            cname = request.data.get("cname")

            data = {
                "cname": cname
            }

            serializer = CategorySerializer(data=data)
            if serializer.is_valid():
                serializer.save()

                return Response({"message": "Category Added successfully"})
            else:
                return Response({"error": "Failed to add category", "details": serializer.errors}, status=400)
    if request.method == 'DELETE':
        cid = request.GET.get("cid")
        cat = Category.objects.filter(cid=cid).first()

        if cat:
            cat.delete()
            return Response({"message": "Category deleted successfully"})

        else:
            return Response({"error": "Category not found"}, status=404)


@csrf_exempt
@api_view(['GET', 'DELETE'])
@permission_classes([IsAuthenticated])
def users(request):

    if request.method == 'GET':
        user = CustomUser.objects.all()

        return Response({
            "users": list(user.values("uid", "name", "email", "username", "phone", "city", "state")),
        })

    if request.method == 'DELETE':
        uid = request.GET.get("uid")
        user = CustomUser.objects.filter(uid=uid).first()

        if user:
            user.delete()
            return Response({"message": "User deleted successfully"})

        else:
            return Response({"error": "User not found"}, status=404)


@csrf_exempt
@api_view(['GET', 'POST', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def admincupon(request):

    if request.method == 'GET':
        cupons = Cupon.objects.all()
        serializer = CuponSerializer(cupons, many=True)
        return Response({"cupons": serializer.data})
    elif request.method == 'POST':
        cupon_code = request.data.get("cupon_code")
        discount_percentage = request.data.get("discount_percentage")
        valid_from = request.data.get("valid_from")
        valid_to = request.data.get("valid_to")
        active = request.data.get("active", True)

        data = {
            "cupon_code": cupon_code,
            "discount_percentage": discount_percentage,
            "valid_from": valid_from,
            "valid_to": valid_to,
            "active": active
        }

        serializer = CuponSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Cupon added successfully"})
        else:
            return Response({"error": "Failed to add cupon", "details": serializer.errors}, status=400)
    elif request.method == 'PATCH' or request.method == 'PUT':
        cid = request.GET.get("cid")
        cupon = Cupon.objects.filter(cupon_id=cid).first()

        if cupon:
            cupon.cupon_code = request.data.get("cupon_code", cupon.cupon_code)
            cupon.discount_percentage = request.data.get(
                "discount_percentage", cupon.discount_percentage)
            cupon.valid_from = request.data.get("valid_from", cupon.valid_from)
            cupon.valid_to = request.data.get("valid_to", cupon.valid_to)
            cupon.active = request.data.get("active", cupon.active)
            cupon.save()

            return Response({"message": "Cupon updated successfully"})
        else:
            return Response({"error": "Cupon not found"}, status=404)
    elif request.method == 'DELETE':
        cid = request.GET.get("cid")
        cupon = Cupon.objects.filter(cupon_id=cid).first()

        if cupon:
            cupon.delete()
            return Response({"message": "Cupon deleted successfully"})

        else:
            return Response({"error": "Cupon not found"}, status=404)


# @csrf_exempt
# @api_view(['GET'])
# @authentication_classes([])
# @permission_classes([AllowAny])
# def admin_dashboard(request):

#     now = date.today()
#     this_month = now.replace(day=1)
#     last_month = (this_month - timedelta(days=1)).replace(day=1)

#     # ── 1. KPI Stats ─────────────────────────────────────────────────
#     total_orders = Order.objects.count()
#     total_revenue = Order.objects.filter(
#         status='delivered'
#     ).aggregate(rev=Sum('total_amount'))['rev'] or 0

#     this_month_orders = Order.objects.filter(
#         created_at__gte=this_month).count()
#     last_month_orders = Order.objects.filter(
#         created_at__gte=last_month, created_at__lt=this_month
#     ).count()

#     this_month_revenue = Order.objects.filter(
#         created_at__gte=this_month, status='delivered'
#     ).aggregate(rev=Sum('total_amount'))['rev'] or 0
#     last_month_revenue = Order.objects.filter(
#         created_at__gte=last_month, created_at__lt=this_month, status='delivered'
#     ).aggregate(rev=Sum('total_amount'))['rev'] or 0

#     total_products = Product.objects.count()
#     active_cupons = Cupon.objects.filter(active=True).count()

#     avg_order_value = round(float(total_revenue) /
#                             total_orders, 2) if total_orders else 0

#     def growth(current, previous):
#         if not previous:
#             return 100.0
#         return round(((current - previous) / previous) * 100, 1)

#     stats = {
#         "total_orders":        total_orders,
#         "total_revenue":       float(total_revenue),
#         "avg_order_value":     avg_order_value,
#         "total_products":      total_products,
#         "active_cupons":       active_cupons,
#         "this_month_orders":   this_month_orders,
#         "this_month_revenue":  float(this_month_revenue),
#         "orders_growth":       growth(this_month_orders,  last_month_orders),
#         "revenue_growth":      growth(this_month_revenue, last_month_revenue),
#     }

#     # ── 2. Monthly Sales (last 12 months) ─────────────────────────────
#     twelve_months_ago = now - timedelta(days=365)

#     monthly_sales = (
#         Order.objects
#         .filter(created_at__gte=twelve_months_ago, status='delivered')
#         .annotate(month=TruncMonth('created_at'))
#         .values('month')
#         .annotate(revenue=Sum('total_amount'), orders=Count('order_id'))
#         .order_by('month')
#     )

#     monthly_sales_data = [
#         {
#             "month":   entry['month'].strftime('%b %Y'),
#             "revenue": float(entry['revenue']),
#             "orders":  entry['orders'],
#         }
#         for entry in monthly_sales
#     ]

#     # ── 3. Most Ordered Products (top 8) ──────────────────────────────
#     most_ordered = (
#         Product.objects
#         .annotate(order_count=Count('orderitem__order'))
#         .values('product_id', 'name', 'price', 'order_count')
#         .order_by('-order_count')[:8]
#     )

#     most_ordered_data = [
#         {
#             "product_id":  p['product_id'],
#             "name":        p['name'],
#             "price":       float(p['price']),
#             "order_count": p['order_count'],
#         }
#         for p in most_ordered
#     ]

#     # ── 4. Orders by Status ───────────────────────────────────────────
#     status_breakdown = (
#         Order.objects
#         .values('status')
#         .annotate(count=Count('order_id'))
#         .order_by('status')
#     )

#     status_data = [
#         {"status": s['status'], "count": s['count']}
#         for s in status_breakdown
#     ]

#     # ── 5. Recent Orders (latest 10) ──────────────────────────────────
#     recent_orders = Order.objects.order_by('-created_at')[:10]

#     recent_orders_data = [
#         {
#             "order_id":      o.order_id,
#             "customer_name": o.customer_name,
#             "total_amount":  float(o.total_amount),
#             "status":        o.status,
#             "created_at":    o.created_at.strftime('%Y-%m-%d'),
#         }
#         for o in recent_orders
#     ]

#     # ── Final Response ────────────────────────────────────────────────
#     return Response({
#         "stats":         stats,
#         "monthly_sales": monthly_sales_data,
#         "most_ordered":  most_ordered_data,
#         "status_breakdown": status_data,
#         "recent_orders": recent_orders_data,
#     })
@csrf_exempt
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_dashboard(request):

    today = date.today()
    now = timezone.now()
    # first day of current month
    this_month = today.replace(day=1)
    # first day of last month
    last_month = (this_month - timedelta(days=1)).replace(day=1)

    total_orders = Order.objects.count()
    total_revenue = Order.objects.aggregate(rev=Sum('total_bill'))['rev'] or 0
    total_users = CustomUser.objects.count()
    total_products = Product.objects.count()
    active_cupons = Cupon.objects.filter(
        active=True, valid_to__gte=today).count()
    total_reviews = Review.objects.count()
    avg_rating = Review.objects.aggregate(avg=Avg('star'))['avg']
    avg_rating = round(float(avg_rating), 1) if avg_rating else 0.0

    avg_order_value = round(float(total_revenue) /
                            total_orders, 2) if total_orders else 0

    this_month_orders = Order.objects.filter(
        order_date__gte=this_month).count()
    last_month_orders = Order.objects.filter(
        order_date__gte=last_month, order_date__lt=this_month
    ).count()

    this_month_revenue = Order.objects.filter(
        order_date__gte=this_month
    ).aggregate(rev=Sum('total_bill'))['rev'] or 0

    last_month_revenue = Order.objects.filter(
        order_date__gte=last_month, order_date__lt=this_month
    ).aggregate(rev=Sum('total_bill'))['rev'] or 0

    def growth(curr, prev):
        if not prev:
            return 100.0
        return round(((curr - prev) / prev) * 100, 1)

    stats = {
        "total_orders":       total_orders,
        "total_revenue":      float(total_revenue),
        "total_users":        total_users,
        "total_products":     total_products,
        "active_cupons":      active_cupons,
        "avg_order_value":    avg_order_value,
        "total_reviews":      total_reviews,
        "avg_rating":         avg_rating,
        "this_month_orders":  this_month_orders,
        "this_month_revenue": float(this_month_revenue),
        "revenue_growth":     growth(this_month_revenue, last_month_revenue),
        "orders_growth":      growth(this_month_orders,  last_month_orders),
    }

    twelve_ago = today - timedelta(days=365)

    monthly_qs = (
        Order.objects
        .filter(order_date__gte=twelve_ago)
        .annotate(month=TruncMonth('order_date'))
        .values('month')
        .annotate(revenue=Sum('total_bill'), orders=Count('orderid'))
        .order_by('month')
    )

    monthly_sales = [
        {
            "month":   e['month'].strftime('%b %Y'),
            "revenue": float(e['revenue'] or 0),
            "orders":  e['orders'],
        }
        for e in monthly_qs
    ]

    status_qs = (
        Order.objects
        .values('order_status')
        .annotate(count=Count('orderid'))
        .order_by('order_status')
    )
    status_breakdown = [
        {"status": s['order_status'], "count": s['count']}
        for s in status_qs
    ]

    most_ordered_qs = (
        OrderItems.objects
        .values('productid__pid', 'productid__pname', 'productid__price')
        .annotate(order_count=Sum('product_quantity'))
        .order_by('-order_count')[:8]
    )
    most_ordered = [
        {
            "product_id":  p['productid__pid'],
            "name":        p['productid__pname'],
            "price":       p['productid__price'],
            "order_count": p['order_count'] or 0,
        }
        for p in most_ordered_qs
    ]

    category_qs = (
        OrderItems.objects
        .values('productid__cid__cid', 'productid__cid__cname')
        .annotate(
            total_revenue=Sum('subtotal'),
            total_orders=Count('order_item_id')
        )
        .order_by('-total_revenue')
    )
    category_data = [
        {
            "category_id": c['productid__cid__cid'],
            "category":    c['productid__cid__cname'],
            "revenue":     float(c['total_revenue'] or 0),
            "orders":      c['total_orders'],
        }
        for c in category_qs
    ]

    payment_qs = (
        Order.objects
        .values('order_payment')
        .annotate(count=Count('orderid'))
        .order_by('order_payment')
    )
    payment_data = [
        {"payment": p['order_payment'], "count": p['count']}
        for p in payment_qs
    ]

    recent_qs = (
        Order.objects
        .select_related('userid')
        .order_by('-order_date', '-orderid')[:10]
    )
    recent_orders = [
        {
            "order_id":     o.orderid,
            "customer":     o.userid.name,
            "email":        o.userid.email,
            "total_bill":   float(o.total_bill),
            "order_status": o.order_status,
            "order_payment": o.order_payment,
            "order_city":   o.order_city,
            "order_date":   o.order_date.strftime('%Y-%m-%d'),
        }
        for o in recent_qs
    ]

    top_rated_qs = (
        Review.objects
        .values('productid__pid', 'productid__pname')
        .annotate(avg_star=Avg('star'), review_count=Count('review_id'))
        .order_by('-avg_star', '-review_count')[:5]
    )
    top_rated = [
        {
            "product_id":    r['productid__pid'],
            "name":          r['productid__pname'],
            "avg_star":      round(float(r['avg_star']), 1),
            "review_count":  r['review_count'],
        }
        for r in top_rated_qs
    ]

    low_stock = list(
        Product.objects
        .filter(quantity__lte=5)
        .values('pid', 'pname', 'quantity', 'price')
        .order_by('quantity')[:8]
    )

    return Response({
        "stats":            stats,
        "monthly_sales":    monthly_sales,
        "status_breakdown": status_breakdown,
        "most_ordered":     most_ordered,
        "category_data":    category_data,
        "payment_data":     payment_data,
        "recent_orders":    recent_orders,
        "top_rated":        top_rated,
        "low_stock":        low_stock,
    })


@csrf_exempt
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def adminreview(request):

    if request.method == 'GET':
        reviews = Review.objects.all()
        serializer = ReviewSerializer(reviews, many=True)
        data = []
        for review in reviews:
            user = CustomUser.objects.filter(uid=review.userid.uid).first()
            product = Product.objects.filter(pid=review.productid.pid).first()
            data.append({
                "review_id": review.review_id,
                "userid": review.userid.uid,
                "productid": review.productid.pid,
                "orderid": review.orderid.orderid,
                "order_item_id": review.order_item_id.order_item_id,
                "star": review.star,
                "review_text": review.review_text,
                "user_name": user.name if user else None,
                "product_name": product.pname if product else None,
            })

        return Response({"reviews": data})


@api_view(['POST'])
def admin_logout(request):

    refresh_token = request.data.get("refresh")
    if not refresh_token:
        return Response({"error": "Refresh token missing"}, status=400)

    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"message": "Logged out successfully"})
    except Exception as e:
        print("Logout error:", str(e))
        return Response({"error": "Invalid or expired token"}, status=400)
