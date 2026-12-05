from django.db import models
from django.urls import reverse
from apps.catalog.models import ResistanceMarker, Antibiotic, Phage


class StrainType(models.TextChoices):
    CLINICAL = "clinical", "Клинический"
    PROBIOTIC = "probiotic", "Пробиотический"
    REFERENCE = "reference", "Референтный"


class IdMethod(models.TextChoices):
    ROUTINE = "routine", "Рутинные методы"
    VITEK = "vitek", "VITEK 2 Compact"
    MALDI = "maldi", "MALDI-TOF"
    CERT = "cert", "Сертификат (референс)"


class Status(models.TextChoices):
    ACTIVE = "active", "Активен"
    STORED = "stored", "На хранении"
    ISSUED = "issued", "Выдан"
    DISCARDED = "discarded", "Списан"


class RiskLevel(models.TextChoices):
    LOW = "low", "Низкий"
    MEDIUM = "medium", "Средний"
    HIGH = "high", "Высокий"


class Strain(models.Model):
    """Паспорт тест-штамма: клинический изолят, пробиотик или референс."""
    accession = models.CharField("Паспортный №", max_length=30, unique=True,
                                 help_text="КИ-0007, ПБ-0003, ATCC 25922 …")
    strain_type = models.CharField("Тип", max_length=12, choices=StrainType.choices)
    genus_species = models.CharField("Вид (род и вид)", max_length=120)
    biomaterial = models.CharField("Источник / биоматериал", max_length=120, blank=True)
    source_note = models.CharField("Примечание к источнику", max_length=200, blank=True,
                                   help_text="Напр. пара «мать — дитя», ATCC-референс")
    isolation_date = models.DateField("Дата выделения", null=True, blank=True)
    id_method = models.CharField("Метод идентификации", max_length=12,
                                 choices=IdMethod.choices, default=IdMethod.ROUTINE)
    status = models.CharField("Статус", max_length=12, choices=Status.choices,
                              default=Status.ACTIVE)
    risk_level = models.CharField("Уровень риска", max_length=8,
                                  choices=RiskLevel.choices, default=RiskLevel.LOW)

    biochem = models.TextField("Биохимический профиль", blank=True)
    plasmid_profile = models.CharField("Плазмидный профиль (Kado–Lü)", max_length=200, blank=True)
    antagonism = models.CharField("Антагонистическая активность", max_length=240, blank=True)
    notes = models.TextField("Заметки", blank=True)

    resistance_markers = models.ManyToManyField(
        ResistanceMarker, verbose_name="Маркеры резистентности", blank=True, related_name="strains")

    created_at = models.DateTimeField("Создан", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        verbose_name = "Штамм"
        verbose_name_plural = "Штаммы"
        ordering = ["accession"]

    def __str__(self):
        return f"{self.accession} · {self.genus_species}"

    def get_absolute_url(self):
        return reverse("strains:detail", args=[self.pk])

    # --- удобные свойства для шаблонов ---
    @property
    def is_clinical(self):
        return self.strain_type == StrainType.CLINICAL

    @property
    def is_probiotic(self):
        return self.strain_type == StrainType.PROBIOTIC

    @property
    def is_reference(self):
        return self.strain_type == StrainType.REFERENCE

    @property
    def type_tag(self):
        """CSS-класс метки типа (cli/pro/ref), как в прототипе."""
        return {"clinical": "cli", "probiotic": "pro", "reference": "ref"}[self.strain_type]

    @property
    def type_short(self):
        return {"clinical": "клин.", "probiotic": "пробио", "reference": "референс"}[self.strain_type]

    @property
    def purpose_note(self):
        if self.is_reference:
            return ("Контроль качества питательных сред, дисков и методик; "
                    "межлабораторная сопоставимость (CLSI / EUCAST).")
        if self.is_probiotic:
            return ("Оценка антагонистической активности против условно-патогенных "
                    "микроорганизмов, скрининг пробиотических препаратов.")
        return ("Актуальный региональный тест-материал: оценка антимикробных средств, "
                "дезинфектантов и бактериофагов в сравнении с референтными штаммами.")


class Antibiogram(models.Model):
    """Результат диско-диффузионного теста для штамма."""
    S, I, R = "S", "I", "R"
    SIR_CHOICES = [(S, "S — чувствителен"), (I, "I — промежуточный"), (R, "R — устойчив")]

    strain = models.ForeignKey(Strain, verbose_name="Штамм", on_delete=models.CASCADE,
                               related_name="antibiograms")
    antibiotic = models.ForeignKey(Antibiotic, verbose_name="Антибиотик",
                                   on_delete=models.PROTECT)
    result = models.CharField("Результат", max_length=1, choices=SIR_CHOICES)
    zone_mm = models.PositiveSmallIntegerField("Зона, мм", null=True, blank=True)

    class Meta:
        verbose_name = "Антибиотикограмма"
        verbose_name_plural = "Антибиотикограмма"
        unique_together = ("strain", "antibiotic")
        ordering = ["antibiotic__name"]

    def __str__(self):
        return f"{self.antibiotic} — {self.result}"


class PhageTest(models.Model):
    """Оценка фагочувствительности штамма."""
    SPOT, TITRE, OD = "spot", "titre", "od"
    METHOD_CHOICES = [(SPOT, "Spot-test"), (TITRE, "Титрование"), (OD, "Лизис по OD")]

    strain = models.ForeignKey(Strain, verbose_name="Штамм", on_delete=models.CASCADE,
                               related_name="phage_tests")
    phage = models.ForeignKey(Phage, verbose_name="Бактериофаг", on_delete=models.PROTECT)
    method = models.CharField("Метод", max_length=8, choices=METHOD_CHOICES, default=SPOT)
    lysis_percent = models.PositiveSmallIntegerField("Лизис, %", default=0)

    class Meta:
        verbose_name = "Фагочувствительность"
        verbose_name_plural = "Фагочувствительность"
        unique_together = ("strain", "phage")
        ordering = ["phage__name"]

    @property
    def is_sensitive(self):
        return self.lysis_percent > 0

    def __str__(self):
        return f"{self.phage} — {self.lysis_percent}%"
