from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import CropCase, Notification
#from .utils.weather import get_weather_data
#from .utils.recommendations import generate_recommendation
from .ml_model import predict_disease
import json
from django.db.models import Count
from datetime import datetime, timedelta
from django.views.generic import TemplateView


from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import (
    CustomUserCreationForm, 
    CustomAuthenticationForm,
    CustomPasswordResetForm,
    CustomSetPasswordForm
)
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView
)
from django.urls import reverse_lazy

# Registration View
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

# Login View
def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                remember_me = form.cleaned_data.get('remember_me')
                if not remember_me:
                    request.session.set_expiry(0)
                messages.success(request, f'Welcome, {username}!')
                return redirect('dashboard')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

# Logout View
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('login')

# Dashboard View
@login_required
def dashboard_view(request):
    if request.user.role == 'FARMER':
        return render(request, 'accounts/farmer_dashboard.html')
    elif request.user.role == 'AGRONOMIST':
        return render(request, 'accounts/agronomist_dashboard.html')
    elif request.user.role == 'EXTENSION':
        return render(request, 'accounts/extension_dashboard.html')
    else:
        return render(request, 'accounts/dashboard.html')

#Added in new functions
@login_required
def diagnose_crop(request):
    if request.method == 'POST':
        try:
            # Get form data
            image = request.FILES['image']
            lat = request.POST.get('latitude')
            lon = request.POST.get('longitude')
            crop_type = request.POST.get('crop_type')
            
            # Run disease prediction
            disease, confidence = predict_disease(image)
            
            # Get weather data
            weather_data = get_weather_data(lat, lon)
            
            # Generate recommendations
            recommendations = generate_recommendation(disease, weather_data)
            
            # Save the case to database
            case = CropCase.objects.create(
                farmer=request.user,
                crop_type=crop_type,
                disease=disease,
                confidence=confidence,
                latitude=lat,
                longitude=lon,
                weather_data=json.dumps(weather_data),
                recommendations=json.dumps(recommendations),
                image=image
            )
            
            # Prepare response
            response_data = {
                'success': True,
                'disease': disease,
                'confidence': confidence,
                'weather': weather_data,
                'recommendations': recommendations,
                'image_url': case.image.url
            }
            
            return JsonResponse(response_data)
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def send_notification(request):
    if request.method == 'POST':
        try:
            farmer_id = request.POST.get('farmer_id')
            message = request.POST.get('message')
            
            notification = Notification.objects.create(
                sender=request.user,
                recipient_id=farmer_id,
                message=message
            )
            
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def case_details(request, case_id):
    try:
        case = CropCase.objects.get(id=case_id)
        weather_data = json.loads(case.weather_data)
        
        response_data = {
            'farmer': case.farmer.username,
            'crop_type': case.crop_type,
            'disease': case.disease,
            'confidence': case.confidence,
            'latitude': case.latitude,
            'longitude': case.longitude,
            'timestamp': case.timestamp.strftime("%Y-%m-%d %H:%M"),
            'weather': weather_data,
            'recommendations': json.loads(case.recommendations),
            'image_url': case.image.url
        }
        
        return JsonResponse(response_data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def extension_analytics(request):
    # Disease distribution data
    disease_dist = CropCase.objects.values('disease').annotate(count=Count('disease')).order_by('-count')
    disease_labels = [item['disease'] for item in disease_dist]
    disease_counts = [item['count'] for item in disease_dist]
    
    # Trend data (last 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    dates = [start_date + timedelta(days=i) for i in range(31)]
    trend_dates = [date.strftime("%b %d") for date in dates]
    
    blight_data = []
    mildew_data = []
    
    for date in dates:
        next_date = date + timedelta(days=1)
        blight_count = CropCase.objects.filter(
            disease='Blight',
            timestamp__gte=date,
            timestamp__lt=next_date
        ).count()
        mildew_count = CropCase.objects.filter(
            disease='Mildew',
            timestamp__gte=date,
            timestamp__lt=next_date
        ).count()
        
        blight_data.append(blight_count)
        mildew_data.append(mildew_count)
    
    context = {
        'disease_labels': json.dumps(disease_labels),
        'disease_counts': json.dumps(disease_counts),
        'trend_dates': json.dumps(trend_dates),
        'blight_data': json.dumps(blight_data),
        'mildew_data': json.dumps(mildew_data),
        'cases': CropCase.objects.all().order_by('-timestamp')[:50]
    }
    
    return render(request, 'accounts/extension_dashboard.html', context)

def case_recommendations(request, case_id):
    try:
        case = CropCase.objects.get(id=case_id)
        recommendations = json.loads(case.recommendations)
        
        return JsonResponse({
            'success': True,
            'recommendations': recommendations
        })
    except CropCase.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Case not found'
        }, status=404)
        
def save_case_to_analytics(request, case_id):
    try:
        case = CropCase.objects.get(id=case_id)
        # Add any additional processing for analytics here
        return JsonResponse({
            'success': True,
            'message': 'Case saved to analytics successfully'
        })
    except CropCase.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Case not found'
        }, status=404)        
#stopped here

#Added this welcome view
class WelcomeView(TemplateView):
    template_name = 'accounts/welcome.html'

# Password Reset Views
class CustomPasswordResetView(PasswordResetView):
    form_class = CustomPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    form_class = CustomSetPasswordForm
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'