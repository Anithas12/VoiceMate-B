from django.db import models

# Create your models here.

from django.contrib.auth.models import User


class Conversation(models.Model) :

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')

    title = models.CharField(max_length=200, default='New Chat')

    language = models.CharField(max_length=10, default='en')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta :

        ordering = ['-created_at']
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'

    def __str__(self):
        return f'{self.title} ({self.user.username})'

    

class RoleChoice(models.TextChoices) :
    USER = 'user','User'
    ASSISTANT =  'assistant','Assistant'
        

class Message(models.Model) :

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')

    role = models.CharField(max_length=10, choices=RoleChoice.choices)

    text = models.TextField()

    audio_file = models.FileField(upload_to='audio/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta :

        ordering = ['created_at']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'

    def __str__(self):
        return f'{self.role} : {self.text[:40]}'

