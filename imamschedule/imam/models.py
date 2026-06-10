from django.db import models
from django import forms
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# User model for MosqueAdmin and Imam only
class User(AbstractUser):
    phone_number = models.CharField(max_length=15, blank=True)
    role = models.CharField(max_length=20, choices=[('admin', 'MosqueAdmin'), ('imam', 'Imam')], default='imam')
    first_name= models.CharField(max_length=100, blank=True)

# Imam model (linked to User)
class Imam(models.Model):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    name= models.CharField(max_length=100, default='unknown')
    no_id = models.CharField(max_length=20, primary_key=True)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.username

# MosqueAdmin model (linked to User)
class MosqueAdmin(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

# CongregationMember is a standalone model (not inheriting User)
class CongregationMember(models.Model):
    congregation_member_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)

    def __str__(self):
        return self.name

# Schedule model (linked to Imam)
class Schedule(models.Model):
    PRAYER_CHOICES = [
        ('SUBUH', 'Subuh'),
        ('ZUHUR', 'Zuhur'),
        ('ASAR', 'Asar'),
        ('MAGHRIB', 'Maghrib'),
        ('ISYA', 'Isya’'),
    ]
    schedule_id = models.AutoField(primary_key=True)
    imam = models.ForeignKey(Imam, on_delete=models.CASCADE)
    date = models.DateField()
    prayer = models.CharField(max_length=10, choices=PRAYER_CHOICES, default='SUBUH')

    def __str__(self):
        return f"Schedule for {self.imam.user.username} on {self.date} at {self.time}"

# Leave model (defines type of leave)
class Leave(models.Model):
    leave_id = models.AutoField(primary_key=True)
    leave_type = models.CharField(max_length=50)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.leave_type

# LeaveRequest model (linked to Imam and Leave)
class LeaveRequest(models.Model):
    request_id = models.AutoField(primary_key=True)
    imam = models.ForeignKey(Imam, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=50)
    leave = models.ForeignKey(Leave, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"LeaveRequest by {self.imam.user.username}"

# Booking model (linked to Imam and CongregationMember)
class Booking(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    booking_id = models.CharField(max_length=20, primary_key=True)
    congregation_name = models.CharField(max_length=255, default='Unknown')
    congregation_phone = models.CharField(max_length=20, default='000000000')
    imam = models.ForeignKey(Imam, on_delete=models.CASCADE, to_field='no_id')
    available_day = models.CharField(max_length=10, default='Isnin')
    book_time = models.TimeField()
    book_date = models.DateField(default=timezone.now)
    venue = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.congregation_name} - {self.imam.user.username} ({self.status})"

class ImamAvailability(models.Model):
    imam = models.ForeignKey(Imam, on_delete=models.CASCADE)
    day = models.CharField(max_length=10, choices=[
        ('Isnin', 'Isnin'),
        ('Selasa', 'Selasa'),
        ('Rabu', 'Rabu'),
        ('Khamis', 'Khamis'),
        ('Jumaat', 'Jumaat'),
        ('Sabtu', 'Sabtu'),
        ('Ahad', 'Ahad'),
    ])
    is_available = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.imam.user.first_name} - {self.day} - {'Available' if self.is_available else 'Not Available'}"
