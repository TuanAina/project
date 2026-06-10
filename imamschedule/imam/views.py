from django.shortcuts import render
from imam.models import User, Imam, MosqueAdmin, CongregationMember, Schedule, Leave, LeaveRequest, Booking, ImamAvailability
from .forms import LeaveRequestForm, ImamProfileForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.hashers import make_password
import uuid
from django.db.models import Q
from django.utils.html import escape
from django.contrib.auth.decorators import login_required
import openpyxl
from django.http import HttpResponse
from datetime import date, timedelta
from django.contrib.auth import logout

# Create your views here.
def index(request):
    schedules = Schedule.objects.all()
    return render(request, 'index.html', {'schedules': schedules})

def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')  # must match HTML 'name' field
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            auth_login(request, user)
            
            # Redirect based on user role (if you want role-based redirection)
            if user.role == 'admin':
                return redirect('admin_home')  # change to your admin home URL name
            elif user.role == 'imam':
                return redirect('imam_home')   # change to your imam home URL name
            else:
                return redirect('index')  # fallback or default page

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')

def imam_login(request):
    if request.method == 'POST':
        no_id = request.POST.get('no_id')
        password = request.POST.get('password')

        try:
 
            imam = Imam.objects.get(no_id=no_id)
            user = imam.user  # Dapatkan User model related

            # Authenticate guna username & password dari User model
            user_auth = authenticate(request, username=user.username, password=password)

            if user_auth is not None:
                login(request, user)
                return redirect('imamhomepage')  # ganti ke URL imam dashboard kamu
            else:
                messages.error(request, 'Invalid password.')
        except Imam.DoesNotExist:
            messages.error(request, 'Imam with this ID does not exist.')

    return render(request, 'loginimam.html')

def book_form(request):
    imams = Imam.objects.all()
    booking= None

    if request.method == 'POST':
        congregation_name = request.POST.get('congregation_name')
        congregation_phone = request.POST.get('congregation_phone')
        imam_id = request.POST.get('imam')
        available_day = request.POST.get('available_day')
        book_time = request.POST.get('book_time')
        venue = request.POST.get('venue')

        imam = Imam.objects.get(no_id=imam_id)

        booking = Booking.objects.create(
            booking_id=str(uuid.uuid4())[:10],
            imam=imam,
            congregation_name=congregation_name,
            congregation_phone=congregation_phone,
            available_day=available_day,
            book_time=book_time,
            venue=venue
        )

    # Untuk availability table
    availability_data = {}
    for imam in imams:
        days = ImamAvailability.objects.filter(imam=imam).values_list('day', flat=True)
        availability_data[imam] = list(days)

    return render(request, 'bookform.html', {
        'imams': imams,
        'availability_data': availability_data,
        'booking':booking
    })


@login_required
def imam_booking_requests(request):
    imam = request.user.imam  # assuming request.user is linked to Imam
    bookings = Booking.objects.filter(imam=imam, status='Pending')
    return render(request, 'imam_approve_bookings.html', {'bookings': bookings})

@login_required
def approve_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    if booking.imam == request.user.imam:
        booking.status = 'Approved'
        booking.save()
    return redirect('imam_booking_requests')

@login_required
def reject_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    if booking.imam == request.user.imam:
        booking.status = 'Rejected'
        booking.save()
    return redirect('imam_booking_requests')

def admin_homepage(request):
    # Contoh: Kira bilangan imam, schedule, booking, member
    total_imams = Imam.objects.count()
    total_schedules = Schedule.objects.count()
    total_bookings = Booking.objects.count()
    total_members = CongregationMember.objects.count()

    context = {
        'total_imams': total_imams,
        'total_schedules': total_schedules,
        'total_bookings': total_bookings,
        'total_members': total_members,
    }
    return render(request, 'adminhomepage.html', context)

def manage_imam_profile(request):
    if request.method == 'POST':
        no_id = request.POST.get('no_id')
        name = request.POST.get('name')

        username = f"imam_{no_id}"
        default_password = "imam123"

        if Imam.objects.filter(no_id=no_id).exists():
            messages.error(request, 'No ID already exists. Please use a different one.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'User with this ID already exists.')
        else:
            user = User.objects.create_user(username=username, password=default_password, first_name=name)
            Imam.objects.create(no_id=no_id, user=user)
            messages.success(request, 'New Imam added successfully.')

    imams = Imam.objects.all()   
    return render(request, 'manageimam.html', {'imams': imams})

def delete_imam(request, no_id):
    imam = get_object_or_404(Imam, no_id=no_id)
    imam.delete()  # delete Imam first (depends on User via FK)

    messages.success(request, "Imam profile deleted successfully.")
    return redirect('manageimam') 

def edit_imam(request, no_id):
    imam = get_object_or_404(Imam, no_id=no_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = imam.user
        user.first_name = name
        user.username = username

        if password:  # Only change password if provided
            user.password = make_password(password)

        user.save()
        messages.success(request, 'Imam profile updated successfully.')
        return redirect('manageimam')

    # Kalau GET method, hantar data imam utk pre-fill form
    return render(request, 'editimam.html', {'imam': imam})

def manage_schedule(request):
    schedules = Schedule.objects.all()
    imams = Imam.objects.all()

    if request.method == 'POST':
        imam_no_id = request.POST.get('imam_no_id')
        date = request.POST.get('date')
        prayer = request.POST.get('prayer')  # Ambil dari form

        imam = get_object_or_404(Imam, no_id=imam_no_id)

        Schedule.objects.create(
            imam=imam,
            date=date,
            prayer=prayer  # Simpan ke database
        )
        messages.success(request, 'Schedule added successfully!')
        return redirect('manageschedule')

    return render(request, 'manageschedule.html', {'schedules': schedules, 'imams': imams})

def delete_schedule(request, schedule_id):
    schedule = get_object_or_404(Schedule, schedule_id=schedule_id)
    schedule.delete()
    messages.success(request, 'Schedule deleted successfully!')
    return redirect('manageschedule')

def imamhomepage(request):
    return render(request, 'imamhomepage.html')

def submit_availability(request):
    imam = request.user.imam
    DAYS_OF_WEEK = ['Isnin', 'Selasa', 'Rabu', 'Khamis', 'Jumaat', 'Sabtu', 'Ahad']

    if request.method == 'POST':
        selected_days = request.POST.getlist('days')

        # Clear existing availability for this imam
        ImamAvailability.objects.filter(imam=imam).delete()

        # Save new availability
        for day in selected_days:
            ImamAvailability.objects.create(imam=imam, day=day)

        messages.success(request, 'Availability updated successfully.')
        return redirect('submitavailability')

    # Existing availability
    existing_days = ImamAvailability.objects.filter(imam=imam).values_list('day', flat=True)

    return render(request, 'submitavailability.html', {
        'days_of_week': DAYS_OF_WEEK,
        'existing_days': existing_days
    })

def view_availability(request):
    # Dapatkan semua imam dan availability mereka
    imams = Imam.objects.all()
    availability_data = {}

    for imam in imams:
        days = ImamAvailability.objects.filter(imam=imam).values_list('day', flat=True)
        availability_data[imam] = list(days)

    return render(request, 'adminavailability.html', {'availability_data': availability_data})

def approve_leave_requests(request):
    leave_requests = LeaveRequest.objects.all()

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        action = request.POST.get('action')  # 'approve' or 'reject'
        leave_request = get_object_or_404(LeaveRequest, request_id=request_id)

        if action == 'approve':
            leave_request.status = 'Approved'
        elif action == 'reject':
            leave_request.status = 'Rejected'
        leave_request.save()
        messages.success(request, 'Leave request updated successfully.')

        return redirect('approverequest')  # URL name

    return render(request, 'approverequest.html', {'leave_requests': leave_requests})

def apply_leave_request(request):
    imam = request.user.imam  # Only logged-in Imam can apply

    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave_request = form.save(commit=False)
            leave_request.imam = imam
            leave_request.status = 'Pending'  # auto set
            leave_request.save()
            messages.success(request, 'Leave request submitted successfully.')
            return redirect('applyrequest')
    else:
        form = LeaveRequestForm()

    return render(request, 'applyrequest.html', {'form': form})

def check_leave_status(request):
    imam = request.user.imam  # dapat imam yang login
    leave_requests = LeaveRequest.objects.filter(imam=imam).order_by('-start_date')
    return render(request, 'checkstatus.html', {'leave_requests': leave_requests})

def update_imam_profile(request):
    imam = request.user.imam  # dapatkan imam berdasarkan user login
    if request.method == 'POST':
        form = ImamProfileForm(request.POST, instance=imam)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('updateprofile')  # ganti dengan nama url sendiri
    else:
        form = ImamProfileForm(instance=imam)
    
    return render(request, 'updateprofile.html', {'form': form})

def signupimam(request):
    if request.method == 'POST':
        no_id = request.POST['no_id']
        full_name = request.POST['full_name']
        phone_number = request.POST['phone_number']
        role = request.POST['role']
        address = request.POST['address']
        password = request.POST['password']

        # Check if no_id/username already exists
        if User.objects.filter(username=no_id).exists():
            return render(request, 'signupimam.html', {
                'error': 'This IC Number has already been registered. Please use a different one.'
            })

        # If unique, proceed to create user
        user = User.objects.create_user(
            username=no_id,
            first_name=full_name,
            password=password
        )
        user.save()

        # Create Imam record
        Imam.objects.create(
            user=user,
            no_id=no_id,
            phone_number=phone_number,
            address=address,
        )

        messages.success(request, "Account successfully created!")
        return redirect('loginimam')

    return render(request, 'signupimam.html')

def view_all_bookings(request):
    bookings = Booking.objects.all().order_by('-booking_id')
    return render(request, 'admin_view_bookings.html', {'bookings': bookings})

def booking_report(request):
    bookings = Booking.objects.all()

    # filter tarikh dan status
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    status = request.GET.get('status')

    if start_date:
        bookings = bookings.filter(book_date__gte=start_date)
    if end_date:
        bookings = bookings.filter(book_date__lte=end_date)
    if status and status != "All":
        bookings = bookings.filter(status=status)

    context = {
        'bookings': bookings,
    }
    return render(request, 'booking_report.html', context)

def export_bookings_excel(request):
    bookings = Booking.objects.all()

    # sama filter supaya konsisten
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    status = request.GET.get('status')

    if start_date:
        bookings = bookings.filter(book_date__gte=start_date)
    if end_date:
        bookings = bookings.filter(book_date__lte=end_date)
    if status and status != "All":
        bookings = bookings.filter(status=status)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Booking Report"

    ws.append(['Booking ID', 'Imam', 'Date', 'Time', 'Venue', 'Status'])

    for b in bookings:
        ws.append([
            b.booking_id,
            b.imam.user.first_name,
            str(b.book_date),
            str(b.book_time),
            b.venue,
            b.status
        ])

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = "attachment; filename=booking_report.xlsx"
    wb.save(response)
    return response

def export_availability_excel(request):
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="availability_report.xls"'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Availability')

    # Header
    columns = ['Imam', 'Day', 'Available']
    for col_num, column_title in enumerate(columns):
        ws.write(0, col_num, column_title)

    # Data rows
    rows = ImamAvailability.objects.select_related('imam__user').values_list(
        'imam__user__first_name', 'day', 'is_available'
    )
    for row_num, row in enumerate(rows, start=1):
        for col_num, value in enumerate(row):
            if col_num == 2:  # is_available
                value = "Yes" if value else "No"
            ws.write(row_num, col_num, value)

    wb.save(response)
    return response

def export_leave_requests_excel(request):
    # optionally filter by status
    status_filter = request.GET.get('status')
    leave_requests = LeaveRequest.objects.select_related('imam__user')

    if status_filter:
        leave_requests = leave_requests.filter(status=status_filter)

    # create excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Leave Requests"

    # headers
    ws.append(['Imam', 'Reason', 'Start Date', 'End Date', 'Status'])

    for leave in leave_requests:
        ws.append([
            leave.imam.user.first_name,
            leave.reason,
            leave.start_date.strftime("%Y-%m-%d"),
            leave.end_date.strftime("%Y-%m-%d"),
            leave.status
        ])

    response = HttpResponse(
        content=openpyxl.writer.excel.save_virtual_workbook(wb),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response['Content-Disposition'] = 'attachment; filename=leave_requests.xlsx'
    return response

def report_dashboard(request):
    return render(request, 'reports_dashboard.html')

def view_imam_schedule(request):
    weeks = [1, 2, 3, 4]
    selected_week = request.GET.get('week')
    schedules = []

    if selected_week:
        selected_week = int(selected_week)
        today = date.today()
        # cari minggu pertama bulan ni
        first_day = today.replace(day=1)
        # kira start date minggu dipilih
        start_date = first_day + timedelta(days=(selected_week - 1) * 7)
        end_date = start_date + timedelta(days=6)

        # dapatkan schedule dalam tarikh tersebut
        schedules = Schedule.objects.filter(date__range=(start_date, end_date))

    # untuk ticked hari available
    imam = Imam.objects.get(user=request.user)
    existing_days = ImamAvailability.objects.filter(imam=imam).values_list('day', flat=True)

    days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    context = {
        'weeks': weeks,
        'selected_week': selected_week,
        'schedules': schedules,
        'days_of_week': days_of_week,
        'existing_days': existing_days,
    }
    return render(request, "imamviewschedule.html", context)

def availability_report(request):
    day_filter = request.GET.get('day')  # dapatkan query parameter dari dropdown
    availabilities = ImamAvailability.objects.select_related('imam__user')

    if day_filter:
        availabilities = availabilities.filter(day=day_filter)

    days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    context = {
        'availabilities': availabilities,
        'days_of_week': days_of_week,
        'selected_day': day_filter,
    }
    return render(request, 'availability_report.html', context)

def leave_request_report(request):
    status_filter = request.GET.get('status')
    leave_requests = LeaveRequest.objects.select_related('imam__user')

    if status_filter:
        leave_requests = leave_requests.filter(status=status_filter)

    statuses = ['Pending', 'Approved', 'Rejected']

    context = {
        'leave_requests': leave_requests,
        'statuses': statuses,
        'selected_status': status_filter,
    }
    return render(request, 'leave_request_report.html', context)

def logout_view(request):
    logout(request)
    return redirect('loginimam') 