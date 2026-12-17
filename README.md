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
│   ├── ukazka_ponuky.pdf       # ukážkové PDF
│   └── ponuka_<zakaznik>.pdf   # vygenerované ponuky
├── vygeneruj_ponuku.py   # hlavný skript
├── zadanie.md            # špecifikácia po iteráciách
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
Program sa interaktívne opýta:
1. čísla položiek z vypísaného cenníka oddelené čiarkou (napr. `1, 3, 5`),
2. množstvo pri každej vybranej položke (Enter = 1),
3. výšku zľavy v % (0–50, Enter = bez zľavy),
4. názov / firmu zákazníka a oslovenie.

Pri zlom vstupe (prázdny výber, text, neexistujúce číslo, množstvo 0, zľava mimo 0–50 %) program vypíše chybu a opýta sa znova.

PDF s vybranými položkami sa uloží do `outputs/ponuka_<zakaznik>.pdf` (názov bez diakritiky a medzier).

```
=== DOSTUPNÝ CENNÍK ===
 1. [Požičovňa] Horský bicykel (22,00 € / deň)
 ...
Zadaj čísla položiek oddelené čiarkou (napr. 1, 3, 5): 1, 4
Množstvo – Horský bicykel (deň) [Enter = 1]: 2
Množstvo – Detská sedačka a prilba (deň) [Enter = 1]: 3
Výška zľavy v % (0–50, Enter = 0): 10
Názov / firma zákazníka: Stavba Orava s.r.o.
Oslovenie zákazníka: Vážený pán Novák
Hotovo! Ponukový list bol uložený do: outputs/ponuka_stavba_orava_s_r_o.pdf
```

## Ukážka
Ukážkové PDF: [`outputs/ukazka_ponuky.pdf`](outputs/ukazka_ponuky.pdf)

## Logo
`inputs/logo.png` je zatiaľ provizórne. Neskôr ho stačí prepísať vlastným logom s rovnakým názvom – skript zachová pomer strán (šírka 34 mm).
