# Changelog

## Iterácia 1 – statické PDF (MVP)
- Pridaný `zadanie.md` so špecifikáciou Iterácie 1 (vstupy a výstup, technické pravidlá, vzhľad PDF).
- Vytvorený skript `vygeneruj_ponuku.py` (reportlab, `SimpleDocTemplate` + story, bez `canvas`).
- Funkcie s type hints: `registruj_fonty`, `nacitaj_firmu`, `nacitaj_cennik`, `vytvor_tabulku`, `vygeneruj_pdf` (+ pomocné `vytvor_hlavicku`, `vytvor_suhrn`, `formatuj_cenu`, `vytvor_styly`).
- Registrácia rodiny fontov Arial – funguje diakritika aj znak €.
- Hlavička: neviditeľná 2-stĺpcová tabuľka, logo 34 mm so zachovaným pomerom strán, údaje firmy z `firma.json`.
- Úvod: nadpis, dnešný dátum, platnosť ponuky, zákazník, oslovenie, úvodná veta.
- Tabuľka položiek zo všetkých riadkov `cennik.csv`: popisy v `Paragraph` (zalamovanie), ceny doprava vo formáte `420,00 €`, hlavička `#1F6F43`, striedanie riadkov.
- Súhrn: medzisúčet bez DPH → zľava 10 % → po zľave → DPH 23 % → CELKOM S DPH.
- Päta so záverečnou poznámkou z `firma.json`.
- Ukážkový zákazník je zatiaľ priamo v kóde (Testovací zákazník, zľava 10 %).
- Výstup: `outputs/ponuka_test.pdf`.
