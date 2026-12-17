# Zadanie – Ponukový list

## Iterácia 1 — Statické PDF (MVP)

### A. Vstupy a výstup
- Všetky dáta sa čítajú len z priečinka `inputs/`: `firma.json`, `cennik.csv`, `logo.png`.
- Zatiaľ napevno v kóde: všetky položky z cenníka a ukážkový zákazník (Testovací zákazník, oslovenie „Vážený zákazník“, zľava 10 %).
- Výsledné PDF sa uloží do `outputs/ponuka_test.pdf`.

### B. Technické pravidlá
- Len knižnica `reportlab` cez story: `SimpleDocTemplate`, `Paragraph`, `Spacer`, `Image`, `Table`, `TableStyle`.
- Dáta sa načítajú len zabudovanými modulmi `json` a `csv` v kódovaní UTF-8.
- Zaregistrovaná celá rodina fontov Arial (`registerFontFamily`), aby fungovala diakritika (č, š, ž, ť, ľ, ň) aj znak €.
- Kód rozdelený do funkcií s type hints a slovenskými komentármi: `registruj_fonty`, `nacitaj_firmu`, `nacitaj_cennik`, `vytvor_tabulku`, `vygeneruj_pdf`.

### C. Vzhľad PDF
- Hlavička: neviditeľná 2-stĺpcová tabuľka — vľavo logo (šírka cca 34 mm, zachovaný pomer strán), vpravo údaje firmy z `firma.json`.
- Úvod: nadpis „Cenová ponuka“, dnešný dátum, platnosť ponuky, názov a oslovenie zákazníka, úvodná veta z `firma.json`.
- Tabuľka položiek: dlhé popisy v `Paragraph` (zalamovanie), ceny zarovnané doprava vo formáte `420,00 €`, vlastná HEX farba hlavičky, jemné striedanie riadkov.
- Súhrn pod položkami: Medzisúčet bez DPH → Zľava → Po zľave → DPH → CELKOM S DPH.
- Päta: záverečná poznámka z `firma.json`.

## Iterácia 2 — Interaktívny výber v termináli

### Čo sa mení
- Doteraz išli do PDF všetky položky cenníka a zákazník so zľavou boli napevno v kóde.
- Teraz sa pri spustení vyberú položky aj zadá zákazník, oslovenie a zľava.

### Cenník
- `inputs/cennik.csv` má aspoň 10 položiek.

### Priebeh v termináli
1. Vypíše sa očíslovaný cenník v tvare `N. [kategória] názov (cena / jednotka)`.
2. Zadajú sa čísla položiek oddelené čiarkou (napr. `1, 3, 5`); medzery sú povolené, duplicitné čísla sa vynechajú.
3. Zadá sa zľava v % (Enter = 0 %, desatinná čiarka aj bodka, rozsah 0–100).
4. Zadá sa názov / firma zákazníka a oslovenie (nesmú byť prázdne).
5. Pri neplatnom vstupe program vypíše chybu a otázku zopakuje.
6. PDF obsahuje len vybrané položky a uloží sa do `outputs/ponuka_<zakaznik>.pdf` — názov malými písmenami, bez diakritiky, medzery a ostatné znaky nahradené `_` (napr. `ponuka_stavba_orava_s_r_o.pdf`).
7. Na konci sa vypíše cesta k uloženému PDF.

### Výpočty
- Zľava sa počíta z medzisúčtu, DPH z ceny po zľave.
- Pri zľave 0 % sa riadky „Zľava“ a „Po zľave“ v súhrne nezobrazia.

## Iterácia 3 — Odolnosť, množstvá a ukážkové PDF

### Validácia vstupov
- Program pri zlom vstupe nespadne: vypíše zrozumiteľnú chybu a otázku zopakuje.
- Výber položiek: prázdny vstup, text (napr. `abc`) aj neexistujúce číslo (napr. `99`) sú chyba.
- Zľava: povolený rozsah je 0–50 % (Enter = 0 %), napr. `-5` alebo `80` je chyba.

### Množstvá položiek
- Po výbere sa program pri každej vybranej položke opýta na množstvo (počet kusov / dní).
- Enter = 1, inak len kladné celé číslo (`0`, `-2` aj text sú chyba).

### Tabuľka v PDF
- Stĺpce: Položka, Popis, MJ, **Mn.**, **Cena/j.** (bez DPH), **Spolu bez DPH** (cena/j. × množstvo).
- Šírky stĺpcov spolu 174 mm, aby sa tabuľka zmestila na šírku A4 s okrajmi 18 mm.
- Medzisúčet sa počíta zo stĺpca Spolu bez DPH.

### Ukážkové PDF
- V repozitári je `outputs/ukazka_ponuky.pdf` – aspoň 3 položky s rôznymi množstvami a zľavou 10 %.

## Iterácia 4 — Dávkové spracovanie

### Čo sa mení
- Doteraz sa každá ponuka zadávala ručne cez `input()`, jedna po druhej.
- Teraz sa požiadavky pripravia vopred ako JSON súbory v priečinku `TO_BE_PROCESSED/` a program ich spracuje naraz.

### Formát požiadavky
- Vzor je v `inputs/VZOR_poziadavka.json`:
  - `zakaznik` – názov / firma zákazníka (povinné, neprázdne),
  - `oslovenie` – oslovenie (povinné, neprázdne),
  - `zlava` – zľava v % (číslo 0–50, ak chýba, je 0),
  - `polozky` – neprázdny zoznam `{"cislo": N, "mnozstvo": M}`, kde `cislo` je poradie v cenníku (ako pri výbere v termináli) a `mnozstvo` kladné celé číslo; to isté číslo nesmie byť dvakrát.

### Priebeh
1. Pri spustení program pozrie do `TO_BE_PROCESSED/` (ak neexistuje, vytvorí ho).
2. Ak sú tam súbory `.json`, spracuje ich jeden po druhom v abecednom poradí:
   - PDF uloží do `outputs/ponuka_<zakaznik>.pdf` (názov ako v Iterácii 2),
   - spracovaný súbor presunie do `GENERATED/` (rovnaký názov sa prepíše).
3. Chybný súbor (neplatný JSON, neexistujúca položka, zľava mimo 0–50 %, chýbajúci údaj, zlé množstvo) ostane v `TO_BE_PROCESSED/`, program vypíše chybu a pokračuje ďalším súborom.
4. Ak v `TO_BE_PROCESSED/` nie je žiadny `.json`, program beží interaktívne ako v Iterácii 3.
5. Na konci vypíše, koľko súborov sa podarilo spracovať.

### Log
- O každom súbore sa pripíše riadok do `outputs/spracovanie.log` v tvare `dátum čas · súbor · OK → cesta k PDF` alebo `dátum čas · súbor · CHYBA: dôvod`.
