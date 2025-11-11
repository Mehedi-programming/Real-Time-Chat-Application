from django.shortcuts import render


# Create your views here.
# def index(request):
#     return render(request, "chats/index.html")


# def room(request, room_name):
#     return render(request, "chats/room.html", {"room_name": room_name})



from django.shortcuts import render
from .serializers import *
from .models import *
# from .utils import *
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework .decorators import api_view, permission_classes, authentication_classes
from django.shortcuts import get_object_or_404
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .consumers import *



# Create your views here.
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def room_create(request):
    serializer = RoomCreateSerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    data = serializer.save()
    serializer = RoomDetailsSerializer(data)
    return Response(serializer.data, status=status.HTTP_201_CREATED)
    

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def room_list(request):
    rooms = Room.objects.filter(members=request.user).order_by('-updated_at')
    serializer = RoomListSerializer(rooms, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def room_details(request, room_id):
    room = get_object_or_404(Room, id=room_id, members=request.user)
    serializer = RoomDetailsSerializer(room)
    return Response(serializer.data, status=status.HTTP_200_OK)

    
@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def room_update(request, room_id):
    # Room.objects.filter(id=4).exists()
    room = get_object_or_404(Room, id=room_id, members=request.user)
    serializer = RoomUpdateSerializer(room, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    saved_data = serializer.save()
    return Response(RoomCreateSerializer(saved_data).data, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def add_members(request, room_id):
    room = get_object_or_404(Room, id=room_id, members=request.user)
    serializer = RoomMemberAddSerializer(room, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({"message": "Members added successfully", 'data':serializer.data}, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def remove_members(request, room_id): 
    room = get_object_or_404(Room, id=room_id, members=request.user)
    serializer = RoomMemberDeleteSerializer(room, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({"message": "Members removed successfully"}, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def room_delete(request, room_id):
    room = get_object_or_404(Room, id=room_id, members=request.user)
    room.delete()
    return Response({"message": "Room deleted successfully"}, status=status.HTTP_200_OK)



# @api_view(['PATCH'])
# @permission_classes([IsAuthenticated])
# @authentication_classes([JWTAuthentication])
# def edit_message(request, msg_id):
#     message = get_object_or_404(Message, id=msg_id, sender=request.user)
#     serializer = MessageUpdateSerializer(message, data=request.data, partial=True)
#     serializer.is_valid(raise_exception=True)
#     serializer.save()
#     content = serializer.data.get('content')

#     channel_leyer = get_channel_layer()
#     room_group_name = f"chat_{message.room.id}"
#     async_to_sync(channel_leyer.group_send)(
#         room_group_name,
#         {
#             'type': 'chat.message',  
#             'message': content
#         }
#     )
#     return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def edit_message(request, msg_id):
    message = get_object_or_404(Message, id=msg_id, sender=request.user)
    serializer = MessageUpdateSerializer(message, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    content = serializer.data.get('content')
    channel_layer = get_channel_layer()
    room_group_name = f"chat_{message.room.id}"
    async_to_sync(channel_layer.group_send(
        room_group_name,
        {
            'type':"chat.message",
            'message':content
        }
    ))
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def delete_message(request, msg_id):
    message = get_object_or_404(Message, id=msg_id, sender=request.user)
    message.delete()


    room_group_name = f"chat_{message.room.id}"
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send(
        room_group_name,{
            'type': 'chat.message',
            'message': 'message deleted'
        }
    ))

    return Response({"message":"delete for everyone."}, status=status.HTTP_200_OK)
