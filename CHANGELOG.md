# Changelog

## Iterácia 4 – dávkové spracovanie
- Nové priečinky `TO_BE_PROCESSED/` (požiadavky na spracovanie) a `GENERATED/` (spracované požiadavky).
- Vzor požiadavky `inputs/VZOR_poziadavka.json`, pripravené požiadavky `stavba_orava.json` a `kaviaren_lipa.json`.
- Nové funkcie: `nacitaj_poziadavku` (načítanie a kontrola JSON), `spracuj_davku`, `zapis_log`, `interaktivny_rezim`, `je_cele_cislo`.
- Ak sú v `TO_BE_PROCESSED/` súbory `.json`, spracujú sa naraz; inak program beží interaktívne ako doteraz.
- Chybná požiadavka ostane v `TO_BE_PROCESSED/`, chyba sa vypíše a spracovanie pokračuje.
- Záznam o každom súbore v `outputs/spracovanie.log` (OK / CHYBA s dôvodom).
- `zadanie.md` doplnené o sekciu Iterácia 4, `README.md` o návod na dávkové spracovanie.

## Iterácia 3 – odolnosť, množstvá a ukážkové PDF
- Zľava je obmedzená na 0–50 % (konštanta `MAX_ZLAVA`), pri inej hodnote sa otázka zopakuje.
- Nová funkcia `zadaj_mnozstva` – množstvo pre každú vybranú položku (Enter = 1, len kladné celé číslo).
- Nová funkcia `spolu_polozky` – cena/j. × množstvo; z nej sa počíta medzisúčet.
- Tabuľka v PDF má nové stĺpce Mn. a Spolu bez DPH, šírky stĺpcov upravené na 174 mm.
- Pridané ukážkové PDF `outputs/ukazka_ponuky.pdf` (4 položky, rôzne množstvá, zľava 10 %).
- `zadanie.md` doplnené o sekciu Iterácia 3, `README.md` o množstvá a ukážkové PDF.

## Iterácia 2 – interaktívny výber v termináli
- `cennik.csv` doplnený na 12 položiek.
- Odstránený napevno zadaný zákazník `ZAKAZNIK` – zákazník, oslovenie a zľava sa zadávajú pri spustení.
- Nové funkcie: `vypis_cennik` (očíslovaný cenník), `vyber_polozky` (čísla oddelené čiarkou, kontrola rozsahu, bez duplicít), `zadaj_zlavu` (Enter = 0 %, 0–100), `zadaj_text`, `nazov_suboru`.
- Pri neplatnom vstupe sa otázka zopakuje.
- PDF obsahuje len vybrané položky a ukladá sa do `outputs/ponuka_<zakaznik>.pdf` (bez diakritiky a medzier).
- Pri zľave 0 % sa v súhrne nezobrazujú riadky „Zľava“ a „Po zľave“.
- `zadanie.md` doplnené o sekciu Iterácia 2, `README.md` o návod na interaktívne spustenie.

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
