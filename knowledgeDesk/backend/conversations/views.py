
import json

from django.http import JsonResponse
from django.utils import timezone

from .models import Conversation, Message


def conversation_list(request):

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    if request.method == "GET":
        conversations = Conversation.objects.filter(
            user=request.user
        ).order_by("-updated_at")

        data = []

        for conversation in conversations:
            data.append({
                "id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at.isoformat(),
                "updated_at": conversation.updated_at.isoformat(),
            })

        return JsonResponse({
            "count": len(data),
            "conversations": data
        })

    elif request.method == "POST":
        try:
            body = json.loads(request.body)
            title = body.get("title", "New Conversation").strip()

            if not title:
                return JsonResponse(
                    {"error": "Title cannot be empty"},
                    status=400
                )

            conversation = Conversation.objects.create(
                user=request.user,
                title=title
            )

            return JsonResponse({
                "message": "Conversation created successfully",
                "conversation_id": conversation.id,
                "title": conversation.title
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Method not allowed"}, status=405)


def conversation_messages(request, conversation_id):

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        conversation = Conversation.objects.get(
            id=conversation_id,
            user=request.user
        )
    except Conversation.DoesNotExist:
        return JsonResponse({"error": "Conversation not found"}, status=404)

    if request.method == "GET":
        messages = conversation.messages.order_by("created_at")

        data = []

        for message in messages:
            data.append({
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at.isoformat(),
            })

        return JsonResponse({
            "conversation_id": conversation.id,
            "messages": data
        })

    elif request.method == "POST":
        try:
            body = json.loads(request.body)
            content = body.get("content", "").strip()

            if not content:
                return JsonResponse(
                    {"error": "Message content cannot be empty"},
                    status=400
                )

            message = Message.objects.create(
                conversation=conversation,
                role=Message.Role.USER,
                content=content
            )

            conversation.updated_at = timezone.now()
            conversation.save(update_fields=["updated_at"])

            return JsonResponse({
                "message": "Message created successfully",
                "data": {
                    "id": message.id,
                    "role": message.role,
                    "content": message.content,
                    "created_at": message.created_at.isoformat()
                }
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Method not allowed"}, status=405)


def delete_conversation(request, conversation_id):

    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required"},
            status=401
        )

    if request.method != "DELETE":
        return JsonResponse(
            {"error": "Method not allowed"},
            status=405
        )

    try:
        conversation = Conversation.objects.get(
            id=conversation_id,
            user=request.user
        )

    except Conversation.DoesNotExist:
        return JsonResponse(
            {"error": "Conversation not found"},
            status=404
        )

    conversation.delete()

    return JsonResponse({
        "message": "Conversation deleted successfully"
    })
