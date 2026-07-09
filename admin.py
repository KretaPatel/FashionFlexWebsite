from django.contrib import admin
from home.models import CustomUser
from home.models import Category
from home.models import Product
from home.models import Cart
from home.models import Order
from home.models import OrderItems, Review, Cupon, UsedCupon, Wishlist
# Register your models here.
admin.site.register(CustomUser)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(OrderItems)
admin.site.register(Review)
admin.site.register(Cupon)
admin.site.register(UsedCupon)
admin.site.register(Wishlist)
