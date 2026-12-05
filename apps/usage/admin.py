from django.contrib import admin
from .models import UsageRecord


@admin.register(UsageRecord)
class UsageRecordAdmin(admin.ModelAdmin):
    list_display = ("strain", "researcher", "purpose", "issued_on",
                    "returned_on", "aliquots", "is_returned")
    list_filter = ("issued_on",)
    search_fields = ("strain__accession", "researcher", "purpose")
    autocomplete_fields = ("strain",)

    @admin.display(boolean=True, description="Возвращён")
    def is_returned(self, obj):
        return obj.is_returned
