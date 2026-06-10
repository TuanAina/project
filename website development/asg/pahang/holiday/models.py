from django.db import models

class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    cust_name = models.CharField(max_length=100, unique=True)
    email = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)

class Destination(models.Model):
    destination_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=225)
    location = models.CharField(max_length=225)
    description = models.TextField()

class Tour(models.Model):
    tour_id = models.AutoField(primary_key=True)
    destination_id = models.ForeignKey('Destination', on_delete=models.CASCADE)
    name = models.CharField(max_length=225)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField()

class Booking(models.Model):
    booking_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255,default='null')
    email = models.EmailField(default='example@example.com')  # Default value for existing rows
    location = models.CharField(max_length=255,default='null')
    booking_date = models.DateField()
    status = models.CharField(max_length=100)

# Create your models here.
