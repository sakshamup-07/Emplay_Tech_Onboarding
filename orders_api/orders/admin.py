
from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "item_name",
        "user",
        "quantity",
        "unit_price",
        "status",
        "created_at",
        "total_price"
    
    )

    list_filter = ("status", "created_at")

    search_fields = ("item_name", "user__username")

    ordering = ("-created_at",)

    readonly_fields = ("created_at",)

    list_per_page = 20

    fieldsets = (
        ("Order Information", {
            "fields": ("user", "item_name", "quantity")
        }),
        ("Payment & Status", {
            "fields": ("unit_price", "status")
        }),
        ("Timestamps", {
            "fields": ("created_at",)
        }),
    )
    @admin.display(description="Total of the price")
    def total_price(self, obj):
        return obj.quantity * obj.unit_price
    show_facets = admin.ShowFacets.ALLOW



admin.site.site_header = "Order Management System"
admin.site.site_title = "Order Admin"
admin.site.index_title = "Order Administration Dashboard"
