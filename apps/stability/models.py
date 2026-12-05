from django.db import models
from apps.strains.models import Strain


class StabilityCheck(models.Model):
    """Контроль жизнеспособности и сохранности свойств штамма после хранения."""
    strain = models.ForeignKey(Strain, verbose_name="Штамм", on_delete=models.CASCADE,
                               related_name="stability_checks")
    checked_on = models.DateField("Дата контроля")
    months_since_storage = models.PositiveSmallIntegerField("Срок хранения, мес", default=0)
    viability_log = models.DecimalField("Жизнеспособность, log₁₀ КОЕ/мл",
                                        max_digits=4, decimal_places=1)
    gram = models.CharField("Окраска по Граму", max_length=60, blank=True)
    purity_ok = models.BooleanField("Чистота культуры", default=True)
    key_props_ok = models.BooleanField("Ключевые свойства сохранены", default=True)
    note = models.CharField("Примечание", max_length=200, blank=True)

    # Порог браковки по жизнеспособности (log10), ниже — штамм непригоден
    DISCARD_THRESHOLD = {
        "clinical": 6.0,
        "probiotic": 7.0,
        "reference": 6.0,
    }

    class Meta:
        verbose_name = "Контроль стабильности"
        verbose_name_plural = "Контроль стабильности"
        ordering = ["strain", "months_since_storage"]

    @property
    def threshold(self):
        return self.DISCARD_THRESHOLD.get(self.strain.strain_type, 6.0)

    @property
    def below_threshold(self):
        return float(self.viability_log) < self.threshold

    def __str__(self):
        return f"{self.strain.accession} · {self.checked_on} · {self.viability_log} log"
