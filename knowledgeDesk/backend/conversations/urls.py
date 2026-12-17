from django.urls import path
from . import views

urlpatterns = [
    path("", views.conversation_list, name="conversation-list"),

    path(
        "<int:conversation_id>/messages/",
        views.conversation_messages,
        name="conversation-messages"
    ),
]
