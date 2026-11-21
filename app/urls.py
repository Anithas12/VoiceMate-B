from django.urls import path

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . views import RegisterView, ConversationListCreateView, ConversationDetailView
from . views import SendMessageView, TranscribeView


urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', TokenObtainPairView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    path('conversations/', ConversationListCreateView.as_view()),
    path('conversations/<int:pk>/', ConversationDetailView.as_view()),
    path('conversations/<int:pk>/messages/', SendMessageView.as_view()),
    path('transcribe/', TranscribeView.as_view()),
]