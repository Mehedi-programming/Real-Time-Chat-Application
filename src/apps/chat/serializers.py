from rest_framework import serializers
from .models import *


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username']

class MessageSerializer(serializers.ModelSerializer):
    sent_messages = UserSerializer(read_only=True)

    class Meta: 
        model = Message
        fields = ['id', 'sent_messages', 'content', 'created_at', 'updated_at', 'seened']

    def create(self, validated_data):
        room = self.context.get('room')
        sent_messages = self.context.get('user')
        content = validated_data.get('content')

        if not room or not sent_messages:
            raise serializers.ValidationError("Room and sender are required.")
        if not content:
            raise serializers.ValidationError("Message content cannot be empty.")

        message = Message.objects.create(
            room=room,
            sender=sent_messages,
            content=content
        )
        return message
    

class MessageUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["content"]

    # def update(self, instance, validated_data):
    #     instance.content = validated_data.get("content")
    #     instance.save()
    #     return instance


class RoomCreateSerializer(serializers.ModelSerializer):
    members = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True)
    class Meta:
        model = Room
        fields = ['id', 'room_image', 'name', 'members', 'total_member', 'is_gruop', 'is_private']

    def create(self, validated_data):
        members = validated_data.pop("members", [])
        user = self.context["request"].user
        room = Room.objects.create(**validated_data)
        member_count = len(members)
        room.total_member = member_count
        room.members.set(members +[user])
        
        if member_count > 2:
            room.is_gruop = True
            room.is_private = False
        else:
            room.is_gruop = False
            room.is_private = True
        room.save()
        return room


class RoomDetailsSerializer(serializers.ModelSerializer):
    members = UserSerializer(read_only=True, many=True)
    messages = MessageSerializer(read_only=True, many=True)

    class Meta:
        model = Room
        fields = ['id', 'name', 'room_image', 'members', 'messages', 'total_member', 'is_gruop', 'is_private', 'created_at', 'updated_at']


class RoomListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ['id', 'name', 'room_image']


class RoomUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ["name", "members", "room_image", "total_member"]

    def update(self, instance, validated_data):
        instance.name = validated_data.get("name", instance.name)
        instance.room_image = validated_data.get("room_image", instance.room_image)
        instance.save()
        return instance


class RoomMemberAddSerializer(serializers.ModelSerializer):
    members = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True)
    members = UserSerializer(read_only=True, many=True)
    class Meta:
        model = Room
        fields = ['id',"members", 'total_member']

    def update(self, instance, validated_data):
        members = validated_data.pop('members', [])
        for member in members:
            instance.members.add(member)

        instance.total_member = instance.members.count()
        instance.save()
        return instance

    


    # def update(self, instance, validated_data):
    #     members = validated_data.pop("members", [])
    #     added_count = 0
    #     for member in members:
    #         if member in instance.members.all():
    #             continue  
    #         instance.members.add(member)
    #         added_count += 1
    #     instance.total_member = instance.members.count()
    #     instance.save()
    #     return instance
    

class RoomMemberDeleteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ['id',"members", 'total_member']

    def update(self, instance, validated_data):
        members = validated_data.pop("members", [])
        for member in members:
            instance.members.remove(member)
        # member_count = len(members)
        instance.total_member = instance.members.count()
        instance.save()
        return instance

