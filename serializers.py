from rest_framework import serializers
from .models import Product
from .models import CustomUser
from .models import Cart
from .models import Order
from .models import OrderItems, Review, Cupon, UsedCupon, Wishlist, Category


class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = '__all__'


class CartSerializer(serializers.ModelSerializer):

    pid = ProductSerializer()

    class Meta:
        model = Cart
        fields = ['uid', 'quantity', 'pid', 'color', 'size']


class OrderSerializer(serializers.ModelSerializer):

    class Meta:
        model = Order
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItems
        fields = '__all__'


class OrderItemReadSerializer(serializers.ModelSerializer):
    productid = ProductSerializer()

    class Meta:
        model = OrderItems
        fields = ['order_item_id', 'orderid',
                  'productid', 'product_quantity', 'subtotal', 'color', 'size', 'product_price']


class ReviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = Review
        fields = '__all__'


class CuponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cupon
        fields = '__all__'


class UsedCuponSerializer(serializers.ModelSerializer):
    class Meta:
        model = UsedCupon
        fields = '__all__'


class WishlistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wishlist
        fields = '__all__'


class WishlistReadSerializer(serializers.ModelSerializer):

    productid = ProductSerializer()

    class Meta:
        model = Wishlist
        fields = ['Wishlistid', 'userid', 'productid']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'
