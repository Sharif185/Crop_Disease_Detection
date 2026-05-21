from django.db import models
from django.contrib.auth.models import AbstractUser

from django.contrib.auth import get_user_model #Added import

# Create your models here.
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('FARMER', 'Farmer'),
        ('AGRONOMIST', 'Agronomist'),
        ('EXTENSION', 'Extension Worker'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    
#Added this 
CustomUser = get_user_model()

class CropCase(models.Model):
    farmer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='cases')
    crop_type = models.CharField(max_length=50)
    disease = models.CharField(max_length=100)
    confidence = models.FloatField()
    latitude = models.FloatField()
    longitude = models.FloatField()
    weather_data = models.JSONField()
    recommendations = models.JSONField()
    image = models.ImageField(upload_to='crop_images/')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.farmer.username}'s {self.crop_type} case ({self.disease})"

class Notification(models.Model):
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_notifications')
    recipient = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='received_notifications')
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Notification from {self.sender} to {self.recipient}"    