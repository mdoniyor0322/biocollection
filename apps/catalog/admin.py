from django.contrib import admin
from .models import ResistanceMarker, Antibiotic, Phage, GrowthMedium


@admin.register(ResistanceMarker)
class ResistanceMarkerAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")


@admin.register(Antibiotic)
class AntibioticAdmin(admin.ModelAdmin):
    list_display = ("name", "group")
    list_filter = ("group",)
    search_fields = ("name",)


@admin.register(Phage)
class PhageAdmin(admin.ModelAdmin):
    list_display = ("name", "kind")
    list_filter = ("kind",)
    search_fields = ("name",)


@admin.register(GrowthMedium)
class GrowthMediumAdmin(admin.ModelAdmin):
    list_display = ("name", "purpose")
    search_fields = ("name",)
