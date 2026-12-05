from django.db import models


class ResistanceMarker(models.Model):
    """Маркер антибиотикорезистентности (ESBL, KPC, mecA …)."""
    code = models.CharField("Код", max_length=40, unique=True)
    name = models.CharField("Расшифровка", max_length=160, blank=True)

    class Meta:
        verbose_name = "Маркер резистентности"
        verbose_name_plural = "Маркеры резистентности"
        ordering = ["code"]

    def __str__(self):
        return self.code


class Antibiotic(models.Model):
    """Антибиотик для диско-диффузионного теста."""
    name = models.CharField("Название", max_length=80, unique=True)
    group = models.CharField("Группа", max_length=80, blank=True)

    class Meta:
        verbose_name = "Антибиотик"
        verbose_name_plural = "Антибиотики"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Phage(models.Model):
    """Бактериофаг для оценки фагочувствительности."""
    MONO, POLY = "mono", "poly"
    KIND_CHOICES = [(MONO, "Монофаг"), (POLY, "Поливалентный")]

    name = models.CharField("Название", max_length=120, unique=True)
    kind = models.CharField("Тип", max_length=10, choices=KIND_CHOICES, default=POLY)

    class Meta:
        verbose_name = "Бактериофаг"
        verbose_name_plural = "Бактериофаги"
        ordering = ["name"]

    def __str__(self):
        return self.name


class GrowthMedium(models.Model):
    """Питательная среда (селективная / дифференциальная)."""
    name = models.CharField("Название", max_length=120, unique=True)
    purpose = models.CharField("Назначение", max_length=160, blank=True)

    class Meta:
        verbose_name = "Питательная среда"
        verbose_name_plural = "Питательные среды"
        ordering = ["name"]

    def __str__(self):
        return self.name
