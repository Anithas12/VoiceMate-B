from rest_framework import serializers

from django.contrib.auth.models import User

from . models import Conversation

from . models import Message

class MessageSerializer(serializers.ModelSerializer) :

    class Meta :
        model = Message

        fields = '__all__'

        read_only_fields = ['created_at']

class ConversationSerializer(serializers.ModelSerializer) :

    messages = MessageSerializer(many=True, read_only=True)

    class Meta :

        model = Conversation
        fields = '__all__'
        read_only_fields = ['user', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True)

    class Meta:

        model = User
        fields = ['id', 'username', 'email', 'password']


    def create(self, validated_data):

        return User.objects.create_user(**validated_data)
    