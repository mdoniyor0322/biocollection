from datetime import timedelta
from django.db import models
from django.utils import timezone
from apps.strains.models import Strain


class StorageMethod(models.TextChoices):
    CRYO80 = "cryo80", "Криоконсервация −80 °C"
    LYO = "lyo", "Лиофилизация"
    MINUS20 = "minus20", "Среднесрочн. −20 °C"
    PLUS4 = "plus4", "Краткосрочн. +4 °C (косяк)"


# Видоспецифичные интервалы пересева по умолчанию (дней)
DEFAULT_INTERVAL = {
    StorageMethod.CRYO80: 90,
    StorageMethod.LYO: 730,
    StorageMethod.MINUS20: 180,
    StorageMethod.PLUS4: 30,
}


class StorageUnit(models.Model):
    """Единица хранения штамма (пробирка/ампула) с контролем срока пересева."""
    strain = models.ForeignKey(Strain, verbose_name="Штамм", on_delete=models.CASCADE,
                               related_name="storage_units")
    method = models.CharField("Метод хранения", max_length=10, choices=StorageMethod.choices)
    location = models.CharField("Локация", max_length=120,
                                help_text="Морозильник A · Бокс 2 · B4")
    cryoprotectant = models.CharField("Защитная среда / стабилизатор", max_length=120, blank=True)
    stored_date = models.DateField("Дата закладки")
    review_interval_days = models.PositiveIntegerField(
        "Интервал пересева, дней", default=90,
        help_text="Видоспецифичный интервал до планового пересева")
    replicates = models.PositiveSmallIntegerField("Реплик (пробирок)", default=1)
    viable = models.BooleanField("Жизнеспособен", default=True)
    note = models.CharField("Примечание", max_length=200, blank=True)

    class Meta:
        verbose_name = "Единица хранения"
        verbose_name_plural = "Единицы хранения"
        ordering = ["stored_date"]

    def save(self, *args, **kwargs):
        if not self.review_interval_days:
            self.review_interval_days = DEFAULT_INTERVAL.get(self.method, 90)
        super().save(*args, **kwargs)

    @property
    def review_due(self):
        return self.stored_date + timedelta(days=self.review_interval_days)

    @property
    def days_left(self):
        return (self.review_due - timezone.localdate()).days

    @property
    def state(self):
        """ok / warn / crit — для цветовой индикации, как в прототипе."""
        d = self.days_left
        if d < 0:
            return "crit"
        if d <= 30:
            return "warn"
        return "ok"

    def __str__(self):
        return f"{self.strain.accession} · {self.get_method_display()}"
