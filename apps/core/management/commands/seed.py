"""
Загрузка демонстрационных данных коллекции тест-штаммов.
Идемпотентна: пересоздаёт штаммы и связанные записи, справочники — get_or_create.

    python manage.py seed
"""
from datetime import date
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import ResistanceMarker, Antibiotic, Phage, GrowthMedium
from apps.strains.models import Strain, Antibiogram, PhageTest, StrainType, IdMethod, Status, RiskLevel
from apps.storage.models import StorageUnit, StorageMethod
from apps.stability.models import StabilityCheck
from apps.usage.models import UsageRecord

CL, PB, RF = StrainType.CLINICAL, StrainType.PROBIOTIC, StrainType.REFERENCE

# (accession, type, species, biomaterial, iso, id_method, status, risk,
#  biochem, plasmid, antagonism, [markers], [(abx,SIR)], [(phage,lysis)])
STRAINS = [
 ("КИ-0007", CL, "Klebsiella pneumoniae", "Раневое отделяемое", date(2026,9,12), IdMethod.MALDI, Status.STORED, RiskLevel.HIGH,
  "Лактоза +, уреаза +, цитрат +, подвижность −", "3 плазмиды (~6, 54, 110 кб)", "",
  ["ESBL", "KPC карбапенемаза"],
  [("Меропенем","R"),("Амикацин","I"),("Ципрофлоксацин","R"),("Колистин","S"),("Цефтазидим","R")],
  [("КП-бактериофаг поливал.",0),("Секстафаг",10),("Пиобактериофаг",0)]),
 ("КИ-0012", CL, "Escherichia coli", "Моча", date(2026,9,28), IdMethod.VITEK, Status.ACTIVE, RiskLevel.MEDIUM,
  "Индол +, лактоза +, H₂S −, подвижность +", "2 плазмиды (~2, 90 кб)", "",
  ["ESBL (CTX-M)"],
  [("Цефтриаксон","R"),("Нитрофурантоин","S"),("Ципрофлоксацин","I"),("Фосфомицин","S"),("Меропенем","S")],
  [("Колифаг",65),("Интести-бактериофаг",40)]),
 ("КИ-0023", CL, "Staphylococcus aureus", "Кровь", date(2026,8,2), IdMethod.MALDI, Status.STORED, RiskLevel.MEDIUM,
  "Каталаза +, коагулаза +, маннит +", "1 плазмида (~28 кб)", "",
  ["MRSA (mecA)"],
  [("Оксациллин","R"),("Ванкомицин","S"),("Линезолид","S"),("Клиндамицин","I"),("Гентамицин","R")],
  [("Стафилококковый фаг",55),("Секстафаг",30),("Пиобактериофаг",45)]),
 ("КИ-0031", CL, "Pseudomonas aeruginosa", "Мокрота", date(2026,10,15), IdMethod.VITEK, Status.ISSUED, RiskLevel.HIGH,
  "Оксидаза +, пигмент пиоцианин +, рост 42 °C +", "2 плазмиды (~40, 150 кб)", "",
  ["MBL VIM"],
  [("Меропенем","R"),("Цефтазидим","R"),("Амикацин","I"),("Колистин","S"),("Ципрофлоксацин","R")],
  [("Псевдомонас фаг",70),("Пиобактериофаг",50)]),
 ("КИ-0038", CL, "Enterococcus faecalis", "Моча", date(2026,10,20), IdMethod.VITEK, Status.ACTIVE, RiskLevel.LOW,
  "Эскулин +, рост 6,5% NaCl +, PYR +", "Не выявлены", "",
  [],
  [("Ампициллин","S"),("Ванкомицин","S"),("Гентамицин выс.","S"),("Линезолид","S")],
  [("Энтерококковый фаг",35)]),
 ("КИ-0044", CL, "Acinetobacter baumannii", "Раневое отделяемое", date(2026,11,1), IdMethod.MALDI, Status.ACTIVE, RiskLevel.HIGH,
  "Оксидаза −, рост 44 °C +, глюкоза окисл.", "1 плазмида (~80 кб)", "",
  ["OXA-23", "XDR"],
  [("Меропенем","R"),("Колистин","S"),("Тигециклин","I"),("Амикацин","R")],
  [("Ацинетофаг",0)]),
 ("ПБ-0003", PB, "Lactobacillus rhamnosus", "Грудное молоко", date(2026,9,18), IdMethod.MALDI, Status.STORED, RiskLevel.LOW,
  "Гомоферментатив., каталаза −, рост на МРС +", "1 плазмида (~4 кб)",
  "Выражена: подавляет E. coli, S. aureus (зона 18–22 мм)",
  [],
  [("Ампициллин","S"),("Эритромицин","S"),("Ванкомицин","R"),("Тетрациклин","S")],
  []),
 ("ПБ-0005", PB, "Bifidobacterium longum", "Фекалии ребёнка", date(2026,9,22), IdMethod.MALDI, Status.STORED, RiskLevel.LOW,
  "Анаэроб, F6PPK +, рост на Бифидо-среде +", "Не выявлены",
  "Выражена: подавляет Kl. pneumoniae, Candida (зона 15–20 мм)",
  [],
  [("Ампициллин","S"),("Эритромицин","S"),("Клиндамицин","S")],
  []),
 ("ATCC 25922", RF, "Escherichia coli", "ATCC (референс)", None, IdMethod.CERT, Status.ACTIVE, RiskLevel.LOW,
  "Контрольный штамм для АБ-чувствительности (CLSI/EUCAST)", "Бесплазмидный", "",
  [],
  [("Контроль качества дисков","S")],
  [("Колифаг",60)]),
 ("ATCC 25923", RF, "Staphylococcus aureus", "ATCC (референс)", None, IdMethod.CERT, Status.ACTIVE, RiskLevel.LOW,
  "Контрольный штамм грам(+), зоны диско-диффузии", "—", "",
  [],
  [("Контроль качества дисков","S")],
  [("Стафилококковый фаг",50)]),
 ("ATCC 27853", RF, "Pseudomonas aeruginosa", "ATCC (референс)", None, IdMethod.CERT, Status.ACTIVE, RiskLevel.LOW,
  "Контрольный штамм грам(−) неферментатор", "—", "",
  [],
  [("Контроль качества дисков","S")],
  []),
]

# accession -> (method, location, cryoprotectant, stored_date, interval_days, replicates)
STORAGE = {
 "КИ-0007": (StorageMethod.CRYO80, "Морозильник A · Бокс 2 · B4", "Глицерин 15%", date(2026,9,15), 90, 4),
 "КИ-0023": (StorageMethod.MINUS20, "Морозильник B · Бокс 1 · C2", "Глицерин 20%", date(2026,8,5), 180, 3),
 "ПБ-0003": (StorageMethod.LYO, "Шкаф Л · Ряд 3 · Амп. 12", "Обезжир. молоко + сахароза", date(2026,9,20), 730, 20),
 "ПБ-0005": (StorageMethod.CRYO80, "Морозильник A · Бокс 5 · A1", "Глицерин 15% + МРС", date(2026,9,24), 90, 5),
 "КИ-0044": (StorageMethod.PLUS4, "Холодильник · Штатив 2", "", date(2026,11,2), 30, 1),
 "ATCC 25922": (StorageMethod.LYO, "Шкаф Л · Ряд 1 · Амп. 03", "Сахароза-желатин", date(2026,1,10), 1800, 15),
}

# accession -> [(months, viability_log, gram, purity_ok, props_ok)]
STABILITY = {
 "КИ-0023": [(0,8.9,"Гр(+) кокки",1,1),(1,8.8,"Гр(+) кокки",1,1),(2,8.7,"Гр(+) кокки",1,1),
             (3,8.5,"Гр(+) кокки",1,1),(4,8.1,"Гр(+) кокки",1,1),(5,7.6,"Гр(+) кокки",1,1),(6,7.0,"Гр(+) кокки",1,1)],
 "ПБ-0003": [(0,9.2,"Гр(+) палочки",1,1),(3,9.1,"Гр(+) палочки",1,1),(6,9.1,"Гр(+) палочки",1,1),
             (9,9.0,"Гр(+) палочки",1,1),(12,9.0,"Гр(+) палочки",1,1),(18,8.9,"Гр(+) палочки",1,1),(24,8.9,"Гр(+) палочки",1,1)],
 "КИ-0007": [(0,8.7,"Гр(−) палочки",1,1),(1,8.6,"Гр(−) палочки",1,1),(2,8.6,"Гр(−) палочки",1,1),(3,8.5,"Гр(−) палочки",1,1)],
 "ПБ-0005": [(0,9.0,"Гр(+)",1,1),(1,8.7,"Гр(+)",1,1),(2,8.4,"Гр(+)",1,1),(3,8.0,"Гр(+)",1,1)],
}

USAGE = [
 (date(2026,12,3),"ATCC 25922","Н. Рахимова","Контроль качества диско-диффузии",None,1),
 (date(2026,12,1),"КИ-0023","Д. Ким","Оценка дезинфектанта (полирезист.)",date(2026,12,2),2),
 (date(2026,11,28),"ПБ-0003","Н. Рахимова","Антагонизм против УПМ",date(2026,11,29),1),
 (date(2026,11,25),"КИ-0031","З. Нурузова","Подбор терапевтического фага",None,3),
 (date(2026,11,20),"ПБ-0005","Н. Рахимова","Жизнеспособность после лиофилизации",date(2026,11,20),1),
]

MEDIA = ["Эндо","Мак-Конки","Плоскирева","Желчно-солевой агар","Кровяной агар",
         "Среда Сабуро","Лактоагар","МРС","Бифидоагар"]


class Command(BaseCommand):
    help = "Загрузить демонстрационные данные коллекции"

    @transaction.atomic
    def handle(self, *args, **opts):
        Strain.objects.all().delete()
        UsageRecord.objects.all().delete()

        for n in MEDIA:
            GrowthMedium.objects.get_or_create(name=n)

        for row in STRAINS:
            (acc, typ, sp, bio, iso, idm, st, risk, biochem, plasmid, antag,
             markers, abx, phages) = row
            strain = Strain.objects.create(
                accession=acc, strain_type=typ, genus_species=sp, biomaterial=bio,
                isolation_date=iso, id_method=idm, status=st, risk_level=risk,
                biochem=biochem, plasmid_profile=plasmid, antagonism=antag)
            for code in markers:
                m, _ = ResistanceMarker.objects.get_or_create(code=code)
                strain.resistance_markers.add(m)
            for name, sir in abx:
                a, _ = Antibiotic.objects.get_or_create(name=name)
                Antibiogram.objects.create(strain=strain, antibiotic=a, result=sir)
            for name, lysis in phages:
                ph, _ = Phage.objects.get_or_create(name=name)
                PhageTest.objects.create(strain=strain, phage=ph, lysis_percent=lysis)

        for acc, (method, loc, cryo, stored, interval, rep) in STORAGE.items():
            s = Strain.objects.get(accession=acc)
            StorageUnit.objects.create(
                strain=s, method=method, location=loc, cryoprotectant=cryo,
                stored_date=stored, review_interval_days=interval, replicates=rep)

        for acc, checks in STABILITY.items():
            s = Strain.objects.get(accession=acc)
            for months, vlog, gram, pure, props in checks:
                StabilityCheck.objects.create(
                    strain=s, checked_on=date(2026,12,1), months_since_storage=months,
                    viability_log=vlog, gram=gram, purity_ok=bool(pure), key_props_ok=bool(props))

        for issued, acc, who, purp, ret, al in USAGE:
            s = Strain.objects.get(accession=acc)
            UsageRecord.objects.create(
                strain=s, researcher=who, purpose=purp,
                issued_on=issued, returned_on=ret, aliquots=al)

        self.stdout.write(self.style.SUCCESS(
            f"Загружено: {Strain.objects.count()} штаммов, "
            f"{StorageUnit.objects.count()} ед. хранения, "
            f"{StabilityCheck.objects.count()} контролей, "
            f"{UsageRecord.objects.count()} записей журнала."))
