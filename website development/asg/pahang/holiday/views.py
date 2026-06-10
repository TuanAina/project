from django.shortcuts import render, redirect, get_object_or_404
from .models import User, Destination, Tour, Booking
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.http import HttpResponse
from django import forms

def signup(request):
    profile1 = User.objects.all().values()  
   
    if request.method == 'POST':
        cust_name = request.POST['cust_name']
        email = request.POST['email']
        password = request.POST['password']
        phone_number = request.POST['phone_number']
        # For file upload, you need to get the file from request.FILES
        #profile_picture = request.FILES.get('profile_picture') 
      


        # Create the new Student object
        data = User(
            cust_name = cust_name,
            email = email,
            password=password,
            phone_number = phone_number,
            #profile_picture=profile_picture,
         
        )
        data.save()

        context = {
            'userid': profile1,  
            
            'message': ' YOUR ACCOUNT HAS BEEN SAVED'  
        }

        return render(request, "signup.html", context)
    else:
        context = {
            'userid': profile1, 
            'message': '',
        }

    return render(request, 'signup.html', context)

def login(request):
    if request.method == 'POST':
        # Retrieve username and password from the POST request
        username = request.POST.get('cust_name')
        password = request.POST.get('password')

        # Authenticate the user
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # If user is authenticated, log them in
            auth_login(request, user)
            return redirect('index')  # Change 'home' to your desired redirect URL
        else:
            # If authentication fails, return an error message
            error_message = 'Invalid username or password.'
            return render(request, 'login.html', {'error_message': error_message})
    
    # For GET requests, simply render the login page
    return render(request, 'login.html')

def booking(request, booking_id=None):
    if request.method == "POST":
        # Capture form data
        name = request.POST.get('name')
        email = request.POST.get('email')
        location = request.POST.get('location')
        booking_date = request.POST.get('booking_date')
        status = request.POST.get('status')

        # Create and save new booking data
        if name and email and location and booking_date and status:  # Validate inputs
            if booking_id:  # Update existing booking
                data = Booking.objects.get(id=booking_id)
                data.name = name
                data.email = email
                data.location = location
                data.booking_date = booking_date
                data.status = status
                data.save()
                message = 'Booking successfully updated!'
            else:  # Create new booking
                data = Booking(
                    name=name,
                    email=email,
                    location=location,
                    booking_date=booking_date,
                    status=status
                )
                data.save()
                message = 'Booking successfully saved!'

            # Get the recently submitted booking
            submitted_booking = Booking.objects.filter(booking_id=data.booking_id).values().first()
        else:
            message = 'Failed to save booking. Please ensure all fields are filled out.'
            submitted_booking = None

        # Prepare context for rendering after POST
        context = {
            'message': message,
            'submitted_booking': submitted_booking
        }
        return render(request, "booking.html", context)

    else:
        # GET request
        context = {
            'message': '',
            'submitted_booking': None,  # No submitted booking initially
        }
        return render(request, 'booking.html', context)

def index(request):
    return render(request, 'index.html')

def indexstaff(request):
    return render(request, 'indextour.html')

def tourstaff(request):
    tours = Tour.objects.all()
    return render(request, 'tourstaff.html',  {'tours': tours})

def destination(request):
    destination = Destination.objects.all()
    return render(request, 'destination.html', {'destination': destination})

def tours(request):
    tours = Tour.objects.all()  # Fetch all tours from the database
    return render(request, 'tours.html', {'tours': tours})

def search_destinations(request):
    query = request.GET.get('q')
    if query:
        # Perform a case-insensitive search on the 'name' field
        destinations = Destination.objects.filter(name__icontains=query)
    else:
        destinations = Destination.objects.all()

    return render(request, 'destination.html', {'destinations': destinations})

def add_tour(request):
    if request.method == 'POST':
        form = TourForm(request.POST)
        if form.is_valid():
            form.save()  # Save the new tour to the database
            return redirect('tourstaff')  # Redirect to the tour list
    else:
        form = TourForm()
    return render(request, 'add_tour.html', {'form': form})

def invoice(request):
    bookings = Booking.objects.all()  # Fetch all bookings
    return render(request, "invoice.html", {'bookings': bookings})

def update_booking(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            return redirect('invoice')  # Redirect to a success page or another view
    else:
        form = BookingForm(instance=booking)
    return render(request, 'update.html', {'form': form})

def update_tour(request, tour_id):
    tour = get_object_or_404(Tour, tour_id=tour_id)
    new_description = request.POST.get('description')

    if new_description:
        tour.description = new_description
        tour.save()  # Save the updated description to the database

    return redirect('tourstaff')

def delete_tour(request, tour_id):
    tour = get_object_or_404(Tour, tour_id=tour_id)
    tour.delete()
    return redirect('tourstaff')  # Redirect to the tours page after deletion
    
    return render(request, 'confirm_delete.html', {'tour': tour})

def delete_booking(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    booking.delete()
    return redirect('invoice')    

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['booking_date', 'status']  # Include status in the fields
        widgets = {
            'status': forms.Select(choices=[
                ('Pending', 'Pending'),
                ('Confirmed', 'Confirmed'),
                ('Cancelled', 'Cancelled'),
                # Add more status options as needed
            ]),
        }

class TourForm(forms.ModelForm):
    class Meta:
        model = Tour
        fields = ['destination_id', 'name', 'price', 'start_date', 'end_date', 'description']
