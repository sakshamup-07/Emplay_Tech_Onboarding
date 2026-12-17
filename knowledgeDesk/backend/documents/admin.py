from django.contrib import admin
from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "title",
        "uploaded_by",
        "uploaded_at",
    )

    search_fields = ("title", "description")

    list_filter = ("uploaded_at",)

    ordering = ("-uploaded_at",)
