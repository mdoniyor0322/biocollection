from django.db import models
from apps.strains.models import Strain


class UsageRecord(models.Model):
    """Запись журнала выдачи/возврата штамма — прослеживаемость использования."""
    strain = models.ForeignKey(Strain, verbose_name="Штамм", on_delete=models.CASCADE,
                               related_name="usage_records")
    researcher = models.CharField("Исследователь", max_length=120)
    purpose = models.CharField("Назначение / исследование", max_length=200)
    issued_on = models.DateField("Выдан")
    returned_on = models.DateField("Возвращён", null=True, blank=True)
    aliquots = models.PositiveSmallIntegerField("Аликвот", default=1)

    class Meta:
        verbose_name = "Запись использования"
        verbose_name_plural = "Журнал использования"
        ordering = ["-issued_on"]

    @property
    def is_returned(self):
        return self.returned_on is not None

    def __str__(self):
        return f"{self.strain.accession} · {self.researcher} · {self.issued_on}"
