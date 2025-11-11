from django.db import models
from django.contrib.auth.models import User
import uuid


# Create your models here.
class Room(models.Model):
    members  = models.ManyToManyField(User, related_name="rooms")
    total_member = models.PositiveIntegerField(default=0)
    name = models.CharField(max_length=200, null=True, blank=True)
    is_gruop = models.BooleanField(default=False)
    room_image = models.ImageField(upload_to='room_images/', null=True, blank=True)
    is_private = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name if self.name else "blank"
            
    class Meta:
        ordering = ['-created_at']


class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    content = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) 
    seened = models.BooleanField(default=False)

