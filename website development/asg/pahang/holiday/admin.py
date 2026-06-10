from django.contrib import admin
from holiday.models import User, Destination, Tour, Booking
# Register your models here.
admin.site.register(User)
admin.site.register(Destination)
admin.site.register(Tour)
admin.site.register(Booking)