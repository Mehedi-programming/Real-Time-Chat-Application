import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from channels.db import database_sync_to_async
from .models import *
from .serializers import *
# from django.shortcuts import get_object_or_404


 
class ChatConsumer(AsyncWebsocketConsumer): 

    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f"chat_{self.room_id}" 
        self.user = self.scope.get("user")


        if self.user and await self.get_room(self.room_id):
            await self.channel_layer.group_add(self.room_group_name, self.channel_name)
            await self.accept()
        else:
            # await self.send(text_data=json.dumps({"error":"Invalid user or room."}))
            # await self.close()
            # await self.accept()
            # await self.send(text_data=json.dumps({"error": "Invalid user or room"}))
            await self.close()


    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)


    async def receive(self, text_data):
        if text_data:
            try:
                data = json.loads(text_data)
                message_text = data.get('message')
                await self.create_message(message_text)
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat.message',  
                        'message': message_text
                    }
                )
            except json.decoder.JSONDecodeError:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "chat.message",
                        "message": "Invalid JSON format."
                    }
                )
        else:
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat.message",
                    "message": "This field is required."
                }
            )

            # print("========================= before json conversion: ")

    async def chat_message(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({'message': message}))


    @database_sync_to_async
    def create_message(self, content):
        room = Room.objects.get(id=self.room_id)
        if not room:
            return f"Room id is not found."
        user = self.scope["user"]
        serializer = MessageSerializer(data={'content': content}, context={'room': room, 'user': user})
        serializer.is_valid(raise_exception=True)
        message = serializer.save()
        return message


    @database_sync_to_async
    def get_room(self, room_id):
        try:
            return Room.objects.get(id=room_id)
        except Room.DoesNotExist:
            return None

        
        