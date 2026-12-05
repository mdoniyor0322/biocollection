from django.shortcuts import render, get_object_or_404
from django.utils import timezone

from apps.strains.models import Strain, StrainType, Status
from apps.storage.models import StorageUnit
from apps.stability.models import StabilityCheck
from apps.usage.models import UsageRecord
from .charts import line_chart


def dashboard(request):
    strains = Strain.objects.all()
    units = list(StorageUnit.objects.select_related("strain"))
    units.sort(key=lambda u: u.days_left)

    tiles = [
        {"k": "Штаммов в коллекции", "v": strains.count(),
         "d": "цель этапа — <b>80</b>", "icon": "flask", "cls": ""},
        {"k": "На хранении", "v": strains.filter(status=Status.STORED).count(),
         "d": "крио · лиофил. · −20 °C", "icon": "snow", "cls": "ok"},
        {"k": "Требуют пересева", "v": sum(1 for u in units if 0 <= u.days_left <= 30),
         "d": "срок ≤ 30 дней", "icon": "cal", "cls": "warn"},
        {"k": "Выданы сейчас", "v": strains.filter(status=Status.ISSUED).count(),
         "d": "в активных исследованиях", "icon": "clip", "cls": ""},
    ]

    composition = [
        ("Клинические", strains.filter(strain_type=StrainType.CLINICAL).count(), "cli", "info"),
        ("Пробиотические", strains.filter(strain_type=StrainType.PROBIOTIC).count(), "pro", "ok"),
        ("Референтные", strains.filter(strain_type=StrainType.REFERENCE).count(), "ref", "faint"),
    ]
    total = strains.count() or 1

    # мини-график: первый клинический штамм с историей стабильности
    mini = None
    demo = Strain.objects.filter(stability_checks__isnull=False).distinct().first()
    if demo:
        checks = list(demo.stability_checks.all())
        mini = {
            "strain": demo,
            "svg": line_chart(
                [float(c.viability_log) for c in checks],
                [f"{c.months_since_storage}" for c in checks],
                checks[0].threshold if checks else 6.0, 300, 140),
        }

    ctx = {
        "page_title": "Обзор",
        "page_sub": f"Состояние коллекции на {timezone.localdate():%d.%m.%Y}",
        "active": "dash",
        "tiles": tiles,
        "due": units[:5],
        "composition": composition,
        "total": total,
        "mini": mini,
        "activity": UsageRecord.objects.select_related("strain")[:5],
        "warn_count": sum(1 for u in units if u.days_left <= 30),
    }
    return render(request, "core/dashboard.html", ctx)


def strain_list(request):
    qs = Strain.objects.prefetch_related("resistance_markers")
    t = request.GET.get("type", "all")
    s = request.GET.get("status", "all")
    if t != "all":
        qs = qs.filter(strain_type=t)
    if s != "all":
        qs = qs.filter(status=s)

    ctx = {
        "page_title": "Реестр штаммов",
        "page_sub": "Паспорта клинических, пробиотических и референтных культур",
        "active": "registry",
        "strains": qs,
        "shown": qs.count(),
        "total": Strain.objects.count(),
        "cur_type": t,
        "cur_status": s,
        "type_choices": StrainType.choices,
        "status_choices": Status.choices,
    }
    template = "strains/_table.html" if request.headers.get("HX-Request") else "strains/list.html"
    return render(request, template, ctx)


def strain_detail(request, pk):
    strain = get_object_or_404(
        Strain.objects.prefetch_related(
            "resistance_markers", "antibiograms__antibiotic",
            "phage_tests__phage", "storage_units"),
        pk=pk)
    ctx = {
        "page_title": "Паспорт штамма",
        "page_sub": "Полная характеристика культуры",
        "active": "registry",
        "s": strain,
        "unit": strain.storage_units.first(),
    }
    return render(request, "strains/detail.html", ctx)


def storage_list(request):
    units = list(StorageUnit.objects.select_related("strain"))
    units.sort(key=lambda u: u.days_left)
    tiles = [
        {"k": "Единиц на хранении", "v": len(units), "d": "активных записей",
         "icon": "snow", "cls": ""},
        {"k": "Истекает ≤ 30 дней", "v": sum(1 for u in units if 0 <= u.days_left <= 30),
         "d": "требуют пересева", "icon": "cal", "cls": "warn"},
        {"k": "Просрочено", "v": sum(1 for u in units if u.days_left < 0),
         "d": "немедленный пересев", "icon": "alert", "cls": "crit"},
    ]
    ctx = {
        "page_title": "Хранение и сроки",
        "page_sub": "Криобанк, лиофилизация и контроль пересевов",
        "active": "storage",
        "units": units,
        "tiles": tiles,
    }
    return render(request, "storage/list.html", ctx)


def stability_list(request):
    strains = Strain.objects.filter(stability_checks__isnull=False).distinct()
    acc = request.GET.get("strain")
    current = strains.filter(accession=acc).first() or strains.first()

    chart_svg, props, checks = None, [], []
    if current:
        checks = list(current.stability_checks.all())
        chart_svg = line_chart(
            [float(c.viability_log) for c in checks],
            [f"{c.months_since_storage}" for c in checks],
            checks[0].threshold if checks else 6.0)
        last = checks[-1]
        props = [
            ("Чистота культуры", "ok" if last.purity_ok else "warn",
             "Чистая" if last.purity_ok else "Загрязнение"),
            ("Окраска по Граму", "ok", last.gram or "—"),
            ("Ключевые свойства", "ok" if last.key_props_ok else "warn",
             "Сохранены" if last.key_props_ok else "Изменены"),
            ("Жизнеспособность", "warn" if last.below_threshold else "ok",
             f"{last.viability_log} log"),
        ]

    ctx = {
        "page_title": "Мониторинг стабильности",
        "page_sub": "Жизнеспособность и сохранность свойств во времени",
        "active": "stability",
        "strains": strains,
        "current": current,
        "chart_svg": chart_svg,
        "props": props,
    }
    return render(request, "stability/list.html", ctx)


def usage_list(request):
    ctx = {
        "page_title": "Журнал использования",
        "page_sub": "Прослеживаемость выдачи штаммов",
        "active": "usage",
        "records": UsageRecord.objects.select_related("strain"),
    }
    return render(request, "usage/list.html", ctx)
