from django.contrib import admin
from .models import StorageUnit


@admin.register(StorageUnit)
class StorageUnitAdmin(admin.ModelAdmin):
    list_display = ("strain", "method", "location", "stored_date",
                    "review_due", "days_left", "replicates", "viable")
    list_filter = ("method", "viable")
    search_fields = ("strain__accession", "strain__genus_species", "location")
    autocomplete_fields = ("strain",)

    @admin.display(description="Срок пересева")
    def review_due(self, obj):
        return obj.review_due

    @admin.display(description="Осталось, дней")
    def days_left(self, obj):
        return obj.days_left
