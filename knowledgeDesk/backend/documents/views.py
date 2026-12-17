
import logging

from django.http import JsonResponse

from .models import Document
from .services import index_document


logger = logging.getLogger(__name__)


def document_list(request):

    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required"},
            status=401
        )

    if request.method == "GET":

        documents = Document.objects.all().order_by("-uploaded_at")

        data = []

        for document in documents:
            data.append({
                "id": document.id,
                "title": document.title,
                "description": document.description,
                "uploaded_by": (
                    document.uploaded_by.username
                    if document.uploaded_by else None
                ),
                "uploaded_at": document.uploaded_at.isoformat(),
            })

        return JsonResponse({
            "count": len(data),
            "documents": data
        })

    elif request.method == "POST":

        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        uploaded_file = request.FILES.get("file")

        if not title:
            return JsonResponse(
                {"error": "Title is required"},
                status=400
            )

        if not uploaded_file:
            return JsonResponse(
                {"error": "File is required"},
                status=400
            )

        if not uploaded_file.name.lower().endswith(".pdf"):
            return JsonResponse(
                {"error": "Only PDF files are supported"},
                status=400
            )

        document = Document.objects.create(
            title=title,
            description=description,
            file=uploaded_file,
            uploaded_by=request.user
        )

        try:
            indexing_result = index_document(document)

            return JsonResponse({
                "message": "Document uploaded and indexed successfully",
                "indexed": True,
                "document": {
                    "id": document.id,
                    "title": document.title,
                    "file": document.file.url,
                    "pages": indexing_result["pages"],
                    "chunks": indexing_result["chunks"]
                }
            }, status=201)

        except Exception:
            logger.exception(
                "Indexing failed for document %s",
                document.id
            )

            return JsonResponse({
                "message": "Document uploaded, but indexing failed",
                "indexed": False,
                "document_id": document.id
            }, status=201)

    return JsonResponse(
        {"error": "Method not allowed"},
        status=405
    )
