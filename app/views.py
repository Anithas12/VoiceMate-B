from django.shortcuts import render

# Create your views here.

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from . serializers import RegisterSerializer, ConversationSerializer, MessageSerializer
from django.shortcuts import get_object_or_404
from . models import Conversation, Message
from . serializers import ConversationSerializer

from . llm import get_ai_reply, LLMError

from django.core.files.base import ContentFile
from . tts import text_to_speech, TTSError

from rest_framework.parsers import MultiPartParser, FormParser
from . stt import speech_to_text, STTError, NoSpeechError


class RegisterView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            
            serializer.save()

            return Response({'message': 'User registered successfully'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ConversationListCreateView(APIView):

    def get(self, request):
        conversations = Conversation.objects.filter(user=request.user)
        serializer = ConversationSerializer(conversations, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ConversationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ConversationDetailView(APIView):

    def get(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk, user=request.user)
        serializer = ConversationSerializer(conversation)
        return Response(serializer.data)


    def patch(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk, user=request.user)
        serializer = ConversationSerializer(conversation, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def delete(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk, user=request.user)
        conversation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



class SendMessageView(APIView):

    def post(self, request, pk):
    
        conversation = get_object_or_404(Conversation, pk=pk, user=request.user)

        text = (request.data.get('text') or '').strip()
        if not text:
            return Response({'error': 'Message cannot be empty.'},
                            status=status.HTTP_400_BAD_REQUEST)

        user_message = Message.objects.create(
            conversation=conversation, role='user', text=text)


        if conversation.title == 'New Chat':
            conversation.title = text[:40]
            conversation.save()

        history = list(conversation.messages.order_by('-created_at')[:20])[::-1]


        try:
            reply_text = get_ai_reply(history, conversation.language)
        except LLMError as e:
            return Response(
                {'error': str(e),
                 'user_message': MessageSerializer(user_message, context={'request': request}).data},
                status=status.HTTP_502_BAD_GATEWAY)

        assistant_message = Message.objects.create(
            conversation=conversation, role='assistant', text=reply_text)

        audio_warning = None
        try:
            audio = text_to_speech(reply_text, conversation.language)
            assistant_message.audio_file.save(
                f'reply_{assistant_message.id}.mp3', ContentFile(audio), save=True)
        except TTSError:
            audio_warning = 'Voice reply is unavailable right now. Showing text only.'


        context = {'request': request}
        return Response(
            {'user_message': MessageSerializer(user_message, context=context).data,
             'assistant_message': MessageSerializer(assistant_message, context=context).data,
             'audio_warning': audio_warning},
            status=status.HTTP_201_CREATED)

    

class TranscribeView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        audio = request.FILES.get('audio')

        if not audio:
            return Response({'error': 'No audio was received. Please record again.'},
                            status=status.HTTP_400_BAD_REQUEST)

        if audio.size == 0:
            return Response({'error': 'The recording is empty. Please record again.'},
                            status=status.HTTP_400_BAD_REQUEST)

        if audio.size > 10 * 1024 * 1024:
            return Response({'error': 'The recording is too long. Please keep it shorter.'},
                            status=status.HTTP_400_BAD_REQUEST)

        language = request.data.get('language', 'en')

        try:
            text = speech_to_text(audio.read(), audio.name, audio.content_type, language)
        except NoSpeechError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except STTError as e:
            return Response({'error': str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        return Response({'text': text}, status=status.HTTP_200_OK)


    