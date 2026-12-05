"""Контекст-процессор: счётчики для бокового меню на каждой странице."""
from apps.strains.models import Strain
from apps.storage.models import StorageUnit


def nav_counts(request):
    return {
        "nav_strain_count": Strain.objects.count(),
        "nav_storage_count": StorageUnit.objects.count(),
    }
