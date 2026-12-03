# Ponukový list – generátor cenovej ponuky do PDF

Python skript, ktorý z údajov o firme a cenníka vygeneruje profesionálny ponukový list (cenovú ponuku) vo formáte PDF. Fiktívna firma: **Oravské pedále s. r. o.** – požičovňa bicyklov v Tvrdošíne.

## Cieľ projektu
- oddeliť dáta (`inputs/`) od kódu, aby sa ponuka dala upraviť bez zásahu do skriptu,
- vygenerovať čitateľné PDF so slovenskou diakritikou, tabuľkou položiek a súhrnom cien s DPH,
- postupne projekt rozširovať po iteráciách (pozri `CHANGELOG.md`).

## Štruktúra
```
ponukovy-list/
├── inputs/
│   ├── firma.json        # údaje o firme, sadzba DPH, platnosť, úvodná a záverečná veta
│   ├── cennik.csv        # položky: kategoria, nazov, popis, jednotka, cena_bez_dph
│   └── logo.png          # logo firmy v hlavičke
├── outputs/
│   └── ponuka_test.pdf   # vygenerovaná ponuka
├── vygeneruj_ponuku.py   # hlavný skript
├── README.md
└── CHANGELOG.md
```

## Spustenie
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install reportlab
python vygeneruj_ponuku.py
```
Výsledok sa uloží do `outputs/ponuka_test.pdf`.

## Technické poznámky
- PDF sa skladá cez `SimpleDocTemplate` a story (`Paragraph`, `Spacer`, `Image`, `Table`), nie cez `canvas`.
- Dáta sa čítajú modulmi `json` a `csv` v kódovaní UTF-8.
- Registruje sa rodina fontov Arial (`C:/Windows/Fonts`), na Linuxe sa pod rovnakým menom použije Liberation Sans alebo Noto Sans – kvôli diakritike a znaku €.

## Logo
`inputs/logo.png` je zatiaľ provizórne. Neskôr ho stačí prepísať vlastným logom s rovnakým názvom – skript zachová pomer strán (šírka 34 mm).
