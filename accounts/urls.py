from django.urls import path
from . import views
from .views import (
    CustomPasswordResetView,
    CustomPasswordResetDoneView,
    CustomPasswordResetConfirmView,
    CustomPasswordResetCompleteView
)

urlpatterns = [
    # Authentication URLs
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Farmer endpoints
    path('diagnose/', views.diagnose_crop, name='diagnose_crop'),
    
    # Agronomist endpoints
    path('send-notification/', views.send_notification, name='send_notification'),
    path('api/case-details/<int:case_id>/', views.case_details, name='case_details'),
    
    # Extension worker endpoints
    path('extension-analytics/', views.extension_analytics, name='extension_analytics'),
    path('api/case-recommendations/<int:case_id>/', views.case_recommendations, name='case_recommendations'),
    path('api/save-case/<int:case_id>/', views.save_case_to_analytics, name='save_case'),
    
    # Password reset URLs
    path('password-reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', 
         CustomPasswordResetConfirmView.as_view(), 
         name='password_reset_confirm'),
    path('password-reset-complete/', CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]