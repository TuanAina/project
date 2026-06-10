from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from .views import invoice, update_booking, delete_booking

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('indexstaff/', views.indexstaff, name='indexstaff'),
    path('tourstaff/', views.tourstaff, name='tourstaff'),
    path('booking/', views.booking, name='booking'),
    path('login/', views.login, name='login'),
    path('destinations/', views.destination, name='destination'),
    path('tours/', views.tours, name='tours'),
    path('search/', views.search_destinations, name='search_destinations'),
    path('destinations/<int:pk>/', views.destination, name='destination'),
    path('invoice/', views.invoice, name='invoice'),
    path('tours/update/<int:tour_id>/', views.update_tour, name='update_tour'),
    path('tours/delete/<int:tour_id>/', views.delete_tour, name='delete_tour'),
    path('update_booking/<int:booking_id>/',views.update_booking, name='update_booking'),
    path('delete_booking/<int:booking_id>/', views.delete_booking, name='delete_booking'),
    path('booking/<int:booking_id>/', views.booking, name='booking'),
    path('tours/add/', views.add_tour, name='add_tour'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)