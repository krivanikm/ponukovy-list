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
