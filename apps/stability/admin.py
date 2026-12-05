from django.contrib import admin
from .models import StabilityCheck


@admin.register(StabilityCheck)
class StabilityCheckAdmin(admin.ModelAdmin):
    list_display = ("strain", "checked_on", "months_since_storage",
                    "viability_log", "purity_ok", "key_props_ok")
    list_filter = ("purity_ok", "key_props_ok")
    search_fields = ("strain__accession", "strain__genus_species")
    autocomplete_fields = ("strain",)
