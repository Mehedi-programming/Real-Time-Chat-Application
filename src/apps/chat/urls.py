from django.urls import path
from .views import *


urlpatterns = [
    path('room-create/', room_create, name='room_create'),
    path('room-update/<int:room_id>/', room_update, name='room_update'),
    path('room-list/', room_list, name='room_list'),
    path('room-details/<int:room_id>/', room_details, name='room_details'),
    path('room-update/<int:room_id>/', room_update, name='room_update'),
    path('add-member/<int:room_id>/', add_members, name='add_members'),
    path('remove-members/<int:room_id>/', remove_members, name='remove_members'),
    path('room-delete/<int:room_id>/', room_delete, name='room_delete'),
    path('edit-message/<int:msg_id>/', edit_message, name='edit_message'),
    path('delete-message/<int:msg_id>/', delete_message, name='message_delete'),
]