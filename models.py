from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.utils.timezone import now

# Create your models here.


class CustomUser(models.Model):
    uid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=300)
    phone = models.CharField(max_length=12)
    city = models.CharField(max_length=10)
    state = models.CharField(max_length=10)


class Category(models.Model):
    cid = models.AutoField(primary_key=True)
    cname = models.CharField(max_length=50)


class Product(models.Model):
    pid = models.AutoField(primary_key=True)
    cid = models.ForeignKey(Category, on_delete=models.CASCADE)
    pname = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    pimage1 = models.ImageField(upload_to='products/')
    pimage2 = models.ImageField(upload_to="products/")
    pimage3 = models.ImageField(upload_to="products/")
    quantity = models.IntegerField(default=1)

    sizes = ArrayField(
        models.CharField(max_length=10),
        blank=True,
        default=list
    )

    colors = ArrayField(
        models.CharField(max_length=20),
        blank=True,
        default=list
    )
    gender = models.CharField(max_length=10, null=True, blank=True)
    type = models.CharField(max_length=100)
    price = models.IntegerField(default=100)


class Cart(models.Model):
    uid = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    pid = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    color = models.CharField(max_length=20, null=True, blank=True)
    size = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        unique_together = ('uid', 'pid', 'color', 'size')

# Order Module


class Order(models.Model):
    orderid = models.AutoField(primary_key=True)
    userid = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    cupon_code = models.CharField(max_length=10, null=True, blank=True)
    order_date = models.DateField(default=now)
    order_address = models.CharField(max_length=100)
    order_city = models.CharField(max_length=10)
    order_state = models.CharField(max_length=10)
    order_pincode = models.IntegerField()
    order_status = models.CharField(max_length=10, default="pending")
    order_payment = models.CharField(max_length=10, default="pending")
    delivery_date = models.DateField(null=True, blank=True)
    delivery_distance = models.IntegerField(null=True, blank=True)
    total_bill = models.IntegerField()


class OrderItems(models.Model):
    order_item_id = models.AutoField(primary_key=True)
    orderid = models.ForeignKey(Order, on_delete=models.CASCADE)
    productid = models.ForeignKey(Product, on_delete=models.CASCADE)
    product_price = models.IntegerField(null=True, blank=True)
    product_quantity = models.IntegerField()
    subtotal = models.IntegerField()
    color = models.CharField(max_length=20, null=True, blank=True)
    size = models.CharField(max_length=10, null=True, blank=True)


# Review Model:
class Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    order_item_id = models.ForeignKey(OrderItems, on_delete=models.CASCADE)
    userid = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    productid = models.ForeignKey(Product, on_delete=models.CASCADE)
    orderid = models.ForeignKey(Order, on_delete=models.CASCADE)
    star = models.IntegerField(null=True, blank=True)
    review_text = models.CharField(max_length=200)


# Cupon Model:
class Cupon(models.Model):
    cupon_id = models.AutoField(primary_key=True)
    cupon_code = models.CharField(max_length=10)
    discount_percentage = models.IntegerField()
    valid_from = models.DateField()
    valid_to = models.DateField()
    active = models.BooleanField(default=True)

# Used Cupon Model:


class UsedCupon(models.Model):
    userid = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    cupon_code = models.ForeignKey(Cupon, on_delete=models.CASCADE)
    used_on = models.DateField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['userid', 'cupon_code'], name='unique_user_cupon')
        ]


# Wishlist:
class Wishlist(models.Model):
    Wishlistid = models.AutoField(primary_key=True)
    userid = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    productid = models.ForeignKey(Product, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['userid', 'productid'], name='unique_user_wishlist')
        ]
