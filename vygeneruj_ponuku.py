"""Generátor cenovej ponuky do PDF z dát v priečinku inputs/."""

import csv
import json
import re
import shutil
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Cesty k vstupom a výstupu (relatívne k umiestneniu skriptu)
ZAKLAD = Path(__file__).resolve().parent
INPUTS = ZAKLAD / "inputs"
OUTPUTS = ZAKLAD / "outputs"
TO_BE_PROCESSED = ZAKLAD / "TO_BE_PROCESSED"
GENERATED = ZAKLAD / "GENERATED"
LOG = OUTPUTS / "spracovanie.log"

# Farby dokumentu
FARBA_HLAVICKY = colors.HexColor("#1F6F43")
FARBA_RIADKU = colors.HexColor("#EEF5F0")
FARBA_CIARY = colors.HexColor("#B9D3C2")

# Najvyššia povolená zľava v %
MAX_ZLAVA = 50

# Kandidáti na súbory fontu Arial (Windows), záložne Liberation/Noto Sans (Linux)
FONTY = {
    "Arial": ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/TTF/LiberationSans-Regular.ttf", "/usr/share/fonts/noto/NotoSans-Regular.ttf"],
    "Arial-Bold": ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/TTF/LiberationSans-Bold.ttf", "/usr/share/fonts/noto/NotoSans-Bold.ttf"],
    "Arial-Italic": ["C:/Windows/Fonts/ariali.ttf", "/usr/share/fonts/TTF/LiberationSans-Italic.ttf", "/usr/share/fonts/noto/NotoSans-Italic.ttf"],
    "Arial-BoldItalic": ["C:/Windows/Fonts/arialbi.ttf", "/usr/share/fonts/TTF/LiberationSans-BoldItalic.ttf", "/usr/share/fonts/noto/NotoSans-BoldItalic.ttf"],
}


def registruj_fonty() -> None:
    """Zaregistruje celú rodinu fontov Arial, aby fungovala diakritika aj znak €."""
    for nazov, kandidati in FONTY.items():
        cesta = next((c for c in kandidati if Path(c).exists()), None)
        if cesta is None:
            raise FileNotFoundError(f"Nenašiel sa súbor fontu pre {nazov}")
        pdfmetrics.registerFont(TTFont(nazov, cesta))
    pdfmetrics.registerFontFamily(
        "Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic"
    )


def nacitaj_firmu(cesta: Path) -> dict:
    """Načíta údaje o firme z JSON súboru."""
    with open(cesta, encoding="utf-8") as subor:
        return json.load(subor)


def nacitaj_cennik(cesta: Path) -> list[dict]:
    """Načíta položky cenníka z CSV a prevedie cenu na číslo."""
    with open(cesta, encoding="utf-8", newline="") as subor:
        polozky = list(csv.DictReader(subor))
    for polozka in polozky:
        polozka["cena_bez_dph"] = float(polozka["cena_bez_dph"])
    return polozky


def formatuj_cenu(suma: float) -> str:
    """Naformátuje sumu po slovensky, napr. 1 234,50 €."""
    text = f"{suma:,.2f}".replace(",", " ").replace(".", ",")
    return f"{text}\u00a0€"


def vypis_cennik(polozky: list[dict]) -> None:
    """Vypíše očíslovaný cenník do terminálu."""
    print("=== DOSTUPNÝ CENNÍK ===")
    for cislo, polozka in enumerate(polozky, start=1):
        print(f"{cislo:2}. [{polozka['kategoria']}] {polozka['nazov']} ({formatuj_cenu(polozka['cena_bez_dph'])} / {polozka['jednotka']})")


def vyber_polozky(polozky: list[dict]) -> list[dict]:
    """Opýta sa na čísla položiek oddelené čiarkou a vráti vybrané položky."""
    while True:
        vstup = input("Zadaj čísla položiek oddelené čiarkou (napr. 1, 3, 5): ")
        try:
            cisla = [int(cast) for cast in vstup.split(",") if cast.strip()]
        except ValueError:
            print("Zadávaj len čísla oddelené čiarkou.")
            continue
        if not cisla:
            print("Vyber aspoň jednu položku.")
            continue
        if any(c < 1 or c > len(polozky) for c in cisla):
            print(f"Čísla musia byť od 1 do {len(polozky)}.")
            continue
        # Duplicitné čísla sa vynechajú, poradie ostane podľa zadania
        return [dict(polozky[c - 1]) for c in dict.fromkeys(cisla)]


def zadaj_mnozstva(polozky: list[dict]) -> None:
    """Pri každej vybranej položke sa opýta na množstvo (Enter = 1, kladné celé číslo)."""
    for polozka in polozky:
        while True:
            vstup = input(f"Množstvo – {polozka['nazov']} ({polozka['jednotka']}) [Enter = 1]: ").strip()
            if not vstup:
                polozka["mnozstvo"] = 1
                break
            try:
                mnozstvo = int(vstup)
            except ValueError:
                print("Zadaj kladné celé číslo, napr. 3.")
                continue
            if mnozstvo > 0:
                polozka["mnozstvo"] = mnozstvo
                break
            print("Množstvo musí byť aspoň 1.")


def zadaj_zlavu() -> float:
    """Opýta sa na výšku zľavy v %, prázdny vstup znamená 0 %."""
    while True:
        vstup = input(f"Výška zľavy v % (0–{MAX_ZLAVA}, Enter = 0): ").strip().replace(",", ".")
        if not vstup:
            return 0
        try:
            zlava = float(vstup)
        except ValueError:
            print("Zadaj číslo, napr. 10.")
            continue
        if 0 <= zlava <= MAX_ZLAVA:
            return zlava
        print(f"Zľava musí byť od 0 do {MAX_ZLAVA} %.")


def zadaj_text(otazka: str) -> str:
    """Opýta sa na neprázdny text."""
    while True:
        text = input(otazka).strip()
        if text:
            return text
        print("Údaj nesmie byť prázdny.")


def nazov_suboru(zakaznik: str) -> str:
    """Z názvu zákazníka vytvorí názov súboru bez diakritiky a medzier."""
    bez_diakritiky = unicodedata.normalize("NFKD", zakaznik).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "_", bez_diakritiky.lower()).strip("_")
    return f"ponuka_{slug or 'zakaznik'}.pdf"


def spolu_polozky(polozka: dict) -> float:
    """Vráti cenu položky bez DPH vynásobenú množstvom."""
    return round(polozka["cena_bez_dph"] * polozka["mnozstvo"], 2)


def vytvor_styly() -> dict[str, ParagraphStyle]:
    """Pripraví štýly odsekov s fontom Arial."""
    zaklad = getSampleStyleSheet()
    return {
        "normal": ParagraphStyle("normal", parent=zaklad["Normal"], fontName="Arial", fontSize=10, leading=13),
        "maly": ParagraphStyle("maly", parent=zaklad["Normal"], fontName="Arial", fontSize=8.5, leading=11),
        "firma": ParagraphStyle("firma", parent=zaklad["Normal"], fontName="Arial", fontSize=9, leading=12, alignment=TA_RIGHT),
        "nadpis": ParagraphStyle("nadpis", parent=zaklad["Title"], fontName="Arial-Bold", fontSize=20, leading=24, alignment=0, textColor=FARBA_HLAVICKY),
        "hlavicka": ParagraphStyle("hlavicka", parent=zaklad["Normal"], fontName="Arial-Bold", fontSize=9, leading=11, textColor=colors.white),
        "hlavicka_vpravo": ParagraphStyle("hlavicka_vpravo", parent=zaklad["Normal"], fontName="Arial-Bold", fontSize=9, leading=11, textColor=colors.white, alignment=TA_RIGHT),
        "vpravo": ParagraphStyle("vpravo", parent=zaklad["Normal"], fontName="Arial", fontSize=9, leading=11, alignment=TA_RIGHT),
    }


def vytvor_hlavicku(firma: dict, styly: dict[str, ParagraphStyle]) -> Table:
    """Vytvorí neviditeľnú 2-stĺpcovú tabuľku: logo vľavo, údaje firmy vpravo."""
    cesta_loga = INPUTS / "logo.png"
    sirka, vyska = ImageReader(str(cesta_loga)).getSize()
    logo_sirka = 34 * mm
    logo = Image(str(cesta_loga), width=logo_sirka, height=logo_sirka * vyska / sirka)
    udaje = Paragraph(
        f"<b>{firma['nazov']}</b><br/>{firma['adresa']}<br/>IČO: {firma['ico']}<br/>{firma['kontakt']}",
        styly["firma"],
    )
    hlavicka = Table([[logo, udaje]], colWidths=[60 * mm, 114 * mm])
    hlavicka.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (-1, 0), (-1, 0), 0),
    ]))
    return hlavicka


def vytvor_tabulku(polozky: list[dict], styly: dict[str, ParagraphStyle]) -> Table:
    """Vytvorí tabuľku položiek so zalamovaním popisov a cenami zarovnanými doprava."""
    data = [[
        Paragraph("Položka", styly["hlavicka"]),
        Paragraph("Popis", styly["hlavicka"]),
        Paragraph("MJ", styly["hlavicka"]),
        Paragraph("Mn.", styly["hlavicka_vpravo"]),
        Paragraph("Cena/j.", styly["hlavicka_vpravo"]),
        Paragraph("Spolu bez DPH", styly["hlavicka_vpravo"]),
    ]]
    for polozka in polozky:
        data.append([
            Paragraph(f"<b>{polozka['nazov']}</b><br/><font size=7.5>{polozka['kategoria']}</font>", styly["maly"]),
            Paragraph(polozka["popis"], styly["maly"]),
            Paragraph(polozka["jednotka"], styly["maly"]),
            Paragraph(str(polozka["mnozstvo"]), styly["vpravo"]),
            Paragraph(formatuj_cenu(polozka["cena_bez_dph"]), styly["vpravo"]),
            Paragraph(formatuj_cenu(spolu_polozky(polozka)), styly["vpravo"]),
        ])

    # Šírky stĺpcov spolu 174 mm = šírka A4 bez okrajov
    tabulka = Table(data, colWidths=[34 * mm, 68 * mm, 11 * mm, 12 * mm, 23 * mm, 26 * mm], repeatRows=1)
    styl = [
        ("BACKGROUND", (0, 0), (-1, 0), FARBA_HLAVICKY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, FARBA_CIARY),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    # Jemné striedanie farby riadkov
    for riadok in range(2, len(data), 2):
        styl.append(("BACKGROUND", (0, riadok), (-1, riadok), FARBA_RIADKU))
    tabulka.setStyle(TableStyle(styl))
    return tabulka


def vytvor_suhrn(polozky: list[dict], firma: dict, zlava_percent: float, styly: dict[str, ParagraphStyle]) -> Table:
    """Vypočíta a vytvorí súhrn: medzisúčet, zľava, po zľave, DPH a celková suma."""
    medzisucet = sum(spolu_polozky(p) for p in polozky)
    zlava = round(medzisucet * zlava_percent / 100, 2)
    po_zlave = medzisucet - zlava
    dph = round(po_zlave * firma["sadzba_dph"] / 100, 2)
    celkom = po_zlave + dph

    riadky = [
        ("Medzisúčet bez DPH", formatuj_cenu(medzisucet)),
    ]
    # Bez zľavy sa riadky so zľavou nezobrazia
    if zlava_percent:
        riadky += [
            (f"Zľava {zlava_percent:g} %", "−" + formatuj_cenu(zlava)),
            ("Po zľave", formatuj_cenu(po_zlave)),
        ]
    riadky += [
        (f"DPH {firma['sadzba_dph']} %", formatuj_cenu(dph)),
        ("<b>CELKOM S DPH</b>", f"<b>{formatuj_cenu(celkom)}</b>"),
    ]
    data = [[Paragraph(nazov, styly["vpravo"]), Paragraph(suma, styly["vpravo"])] for nazov, suma in riadky]
    suhrn = Table(data, colWidths=[50 * mm, 28 * mm], hAlign="RIGHT")
    suhrn.setStyle(TableStyle([
        ("LINEABOVE", (0, -1), (-1, -1), 1, FARBA_HLAVICKY),
        ("BACKGROUND", (0, -1), (-1, -1), FARBA_RIADKU),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return suhrn


def vygeneruj_pdf(firma: dict, polozky: list[dict], zakaznik: dict, cesta: Path) -> None:
    """Poskladá story z jednotlivých častí a uloží PDF."""
    styly = vytvor_styly()
    dnes = date.today()
    platnost = dnes + timedelta(days=firma["platnost_dni"])

    story = [
        vytvor_hlavicku(firma, styly),
        Spacer(1, 10 * mm),
        Paragraph("Cenová ponuka", styly["nadpis"]),
        Paragraph(
            f"Dátum: {dnes:%d. %m. %Y} &nbsp;&nbsp;|&nbsp;&nbsp; Platnosť do: {platnost:%d. %m. %Y} ({firma['platnost_dni']} dní)",
            styly["normal"],
        ),
        Spacer(1, 4 * mm),
        Paragraph(f"Zákazník: <b>{zakaznik['nazov']}</b>", styly["normal"]),
        Spacer(1, 4 * mm),
        Paragraph(f"{zakaznik['oslovenie']},", styly["normal"]),
        Paragraph(firma["uvodna_veta"], styly["normal"]),
        Spacer(1, 6 * mm),
        vytvor_tabulku(polozky, styly),
        Spacer(1, 4 * mm),
        vytvor_suhrn(polozky, firma, zakaznik["zlava_percent"], styly),
        Spacer(1, 10 * mm),
        Paragraph(f"<i>{firma['zaverecna_poznamka']}</i>", styly["maly"]),
    ]

    cesta.parent.mkdir(exist_ok=True)
    doc = SimpleDocTemplate(
        str(cesta), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
        title="Cenová ponuka", author=firma["nazov"],
    )
    doc.build(story)


def je_cele_cislo(hodnota) -> bool:
    """Overí, či je hodnota celé číslo (bool sa nepočíta)."""
    return isinstance(hodnota, int) and not isinstance(hodnota, bool)


def nacitaj_poziadavku(cesta: Path, cennik: list[dict]) -> tuple[list[dict], dict]:
    """Načíta a overí požiadavku z JSON súboru, pri chybe vyhodí ValueError s dôvodom."""
    try:
        with open(cesta, encoding="utf-8") as subor:
            data = json.load(subor)
    except json.JSONDecodeError as chyba:
        raise ValueError(f"neplatný JSON ({chyba.msg}, riadok {chyba.lineno})")
    if not isinstance(data, dict):
        raise ValueError("súbor neobsahuje JSON objekt")

    for kluc in ("zakaznik", "oslovenie"):
        if not isinstance(data.get(kluc), str) or not data[kluc].strip():
            raise ValueError(f"chýba údaj „{kluc}“")

    zlava = data.get("zlava", 0)
    if isinstance(zlava, bool) or not isinstance(zlava, (int, float)):
        raise ValueError("zľava musí byť číslo")
    if not 0 <= zlava <= MAX_ZLAVA:
        raise ValueError(f"zľava {zlava:g} % je mimo rozsahu 0–{MAX_ZLAVA} %")

    zoznam = data.get("polozky")
    if not isinstance(zoznam, list) or not zoznam:
        raise ValueError("chýba zoznam položiek „polozky“")

    polozky = []
    pouzite = set()
    for zaznam in zoznam:
        cislo = zaznam.get("cislo") if isinstance(zaznam, dict) else None
        if not je_cele_cislo(cislo):
            raise ValueError("každá položka musí mať celé číslo „cislo“")
        if not 1 <= cislo <= len(cennik):
            raise ValueError(f"položka {cislo} nie je v cenníku (1–{len(cennik)})")
        if cislo in pouzite:
            raise ValueError(f"položka {cislo} je zadaná viackrát")
        mnozstvo = zaznam.get("mnozstvo")
        if not je_cele_cislo(mnozstvo) or mnozstvo < 1:
            raise ValueError(f"položka {cislo} nemá platné množstvo (kladné celé číslo)")
        pouzite.add(cislo)
        polozky.append(dict(cennik[cislo - 1], mnozstvo=mnozstvo))

    zakaznik = {"nazov": data["zakaznik"].strip(), "oslovenie": data["oslovenie"].strip(), "zlava_percent": zlava}
    return polozky, zakaznik


def zapis_log(nazov: str, sprava: str) -> None:
    """Pripíše riadok o spracovaní súboru do outputs/spracovanie.log."""
    OUTPUTS.mkdir(exist_ok=True)
    cas = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as subor:
        subor.write(f"{cas} · {nazov} · {sprava}\n")


def spracuj_davku(firma: dict, cennik: list[dict], subory: list[Path]) -> None:
    """Spracuje požiadavky z TO_BE_PROCESSED/, úspešné presunie do GENERATED/, chybné nechá na mieste."""
    GENERATED.mkdir(exist_ok=True)
    ok = 0
    for subor in subory:
        try:
            polozky, zakaznik = nacitaj_poziadavku(subor, cennik)
            cesta = OUTPUTS / nazov_suboru(zakaznik["nazov"])
            vygeneruj_pdf(firma, polozky, zakaznik, cesta)
        except (ValueError, OSError) as chyba:
            zapis_log(subor.name, f"CHYBA: {chyba}")
            print(f"✗ {subor.name}: {chyba}")
            continue
        shutil.move(str(subor), str(GENERATED / subor.name))
        vystup = cesta.relative_to(ZAKLAD).as_posix()
        zapis_log(subor.name, f"OK → {vystup}")
        print(f"✓ {subor.name} → {vystup}")
        ok += 1
    print(f"Spracované: {ok} z {len(subory)}. Záznam: {LOG.relative_to(ZAKLAD).as_posix()}")


def interaktivny_rezim(firma: dict, cennik: list[dict]) -> None:
    """Zadanie jednej ponuky cez input() ako v Iterácii 3."""
    vypis_cennik(cennik)
    vybrane = vyber_polozky(cennik)
    zadaj_mnozstva(vybrane)
    zakaznik = {"zlava_percent": zadaj_zlavu()}
    zakaznik["nazov"] = zadaj_text("Názov / firma zákazníka: ")
    zakaznik["oslovenie"] = zadaj_text("Oslovenie zákazníka: ")

    cesta = OUTPUTS / nazov_suboru(zakaznik["nazov"])
    vygeneruj_pdf(firma, vybrane, zakaznik, cesta)
    print(f"Hotovo! Ponukový list bol uložený do: {cesta.relative_to(ZAKLAD).as_posix()}")


if __name__ == "__main__":
    registruj_fonty()
    firma = nacitaj_firmu(INPUTS / "firma.json")
    cennik = nacitaj_cennik(INPUTS / "cennik.csv")

    TO_BE_PROCESSED.mkdir(exist_ok=True)
    poziadavky = sorted(TO_BE_PROCESSED.glob("*.json"))
    if poziadavky:
        spracuj_davku(firma, cennik, poziadavky)
    else:
        interaktivny_rezim(firma, cennik)
