from django.contrib import admin
from .models import Strain, Antibiogram, PhageTest


class AntibiogramInline(admin.TabularInline):
    model = Antibiogram
    extra = 1
    autocomplete_fields = ("antibiotic",)


class PhageTestInline(admin.TabularInline):
    model = PhageTest
    extra = 1
    autocomplete_fields = ("phage",)


@admin.register(Strain)
class StrainAdmin(admin.ModelAdmin):
    list_display = ("accession", "genus_species", "strain_type", "biomaterial",
                    "id_method", "status", "risk_level")
    list_filter = ("strain_type", "status", "id_method", "risk_level")
    search_fields = ("accession", "genus_species", "biomaterial")
    filter_horizontal = ("resistance_markers",)
    inlines = [AntibiogramInline, PhageTestInline]
    fieldsets = (
        ("Идентификация", {
            "fields": ("accession", "strain_type", "genus_species", "id_method",
                       "biomaterial", "source_note", "isolation_date")
        }),
        ("Характеристика", {
            "fields": ("biochem", "plasmid_profile", "antagonism",
                       "resistance_markers", "risk_level")
        }),
        ("Состояние", {"fields": ("status", "notes")}),
    )
