from django.urls import path
from . import views   # views is inside imam app

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.admin_login, name='login'),
    path('loginimam/', views.imam_login, name='loginimam'),
    path('bookform/', views.book_form, name='bookform'),
    path('home/', views.admin_homepage, name='adminhomepage'),
    path('manageimam/', views.manage_imam_profile, name='manageimam'),
    path('deleteimam/<str:no_id>/', views.delete_imam, name='deleteimam'),
    path('editimam/<str:no_id>/', views.edit_imam, name='editimam'),
    path('manageschedule/', views.manage_schedule, name='manageschedule'),
    path('deleteschedule/<int:schedule_id>/', views.delete_schedule, name='deleteschedule'),
    path('imamhomepage/', views.imamhomepage, name='imamhomepage'),
    path('submitavailability/', views.submit_availability, name='submitavailability'),
    path('viewavailability/', views.view_availability, name='viewavailability'),
    path('approverequest/', views.approve_leave_requests, name='approverequest'),
    path('applyrequest/', views.apply_leave_request, name='applyrequest'),
    path('checkstatus/', views.check_leave_status, name='checkstatus'),
    path('updateprofile/', views.update_imam_profile, name='updateprofile'),
    path('signupimam/', views.signupimam, name='signupimam'),
    path('imam/bookings/', views.imam_booking_requests, name='imam_booking_requests'),
    path('imam/bookings/approve/<str:booking_id>/', views.approve_booking, name='approve_booking'),
    path('imam/bookings/reject/<str:booking_id>/', views.reject_booking, name='reject_booking'),
    path('viewbookings/', views.view_all_bookings, name='admin_view_bookings'),
    path('booking_report/', views.booking_report, name='booking_report'),
    path("availability_report/", views.availability_report, name="availability_report"),
    path('leave_request_report/', views.leave_request_report, name='leave_request_report'),
    path("export_availability_excel/", views.export_availability_excel, name="export_availability_excel"),
    path('export_bookings_excel/', views.export_bookings_excel, name='export_bookings_excel'),
    path('export_leave_requests_excel/', views.export_leave_requests_excel, name='export_leave_requests_excel'),
    path('reports/', views.report_dashboard, name='report_dashboard'),
    path("imamviewschedule/", views.view_imam_schedule, name="imamviewschedule"),
    path('logout/', views.logout_view, name='logout'),
]

#usik sini ng templates