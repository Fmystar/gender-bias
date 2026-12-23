# MEISTER Scientific Publication System 1.0.0

Gestalterisch freigegeben am 23. Dezember 2026. Portable wissenschaftliche Publikationsbasis für MEISTER. Kein Website-Theme, keine Forschungsdaten, keine Modell-API. Fachliche Freigabe und Veröffentlichung bleiben je Manuskript separat.

## Installation und Build

Kopiere den gesamten Ordner in ein beliebiges Projekt, ohne weitere Forschungsdateien. Python 3.10+, LuaLaTeX, latexmk, BibTeX, Poppler, CairoSVG, TeX Live latex-extra, luatex, fonts-recommended, publishers, science (siunitx), lang-german, Latin Modern und Cairo erforderlich.

```bash
python -m pip install -r meister-publications/requirements-publications.txt
python meister-publications/setup_fonts.py
python meister-publications/build.py --repeat --epoch 1797984000
```

Der letzte Befehl erzeugt drei unabhängige Referenzen (Englisch zweispaltig und einspaltig, Deutsch zweispaltig). Keine Daten oder externen Forschungsquellen nötig. Offizielle Desktop-Fonts Inter 4.1, Source Serif 4.005, IBM Plex Mono 2.5.0 werden per SHA-256 verifiziert und lokal mit Original-Lizenzhinweisen installiert. Fontdateien werden nicht verteilt. Die explizite Option `--fallback` ist ein nichtkanonischer Prüfmodus, kein stiller Ersatz.

Eigene Manuskripte mit expliziten Namen und Pfaden bauen:

```bash
python meister-publications/build.py --document My-Note=paper/main.tex --repeat
```

Mehrere `--document NAME=PFAD` sind möglich. Ohne Optionen werden nur die Beispiele gebaut. Der Build setzt den gemeinsamen absoluten Fontpfad und erzeugt PDFs, QA und Farb-/Graustufenrenders in `meister-publications/build/`. `--epoch` bzw. SOURCE_DATE_EPOCH pinnt den Buildzeitstempel für reproduzierbare Durchläufe. Ohne Vorgabe wird der aktuelle UTC-Tag als Buildzeit verwendet; das sichtbare Manuskriptdatum ist stets explizit.

## Sprache und Metadaten

Englisch ist Standard. Deutsch: `\\usepackage[german]{meister-paper}`. Babel, Abstract-/Keyword-/Autorenlabel, Dezimaltrennzeichen und PDF-Sprache werden lokalisiert. Verwende bei deutschen Manuskripten passende deutsche Inhalte und Datums-/Statusangaben; Publikationstypen bleiben Research Note, Research Protocol, Working Paper oder Technical Report. Einspaltig durch Weglassen von twocolumn in der Dokumentklasse.

`MeisterSetup` und `MeisterAbstract` definieren Autor, Titel, Untertitel, Datum, Typ, optional Nummer, Version, Status, DOI, ORCID, Keywords. Der Autor ist verpflichtend; keine erfundenen Angaben. PDF-Titel umfasst Untertitel, PDF-Subject enthält Typ, Nummer, Version, Status; DOI und ORCID sind separate verlinkte PDF-Felder. Die freigegebene Typografie und die Originalmarke bleiben unverändert.

## Forschungsintegration

Das Paket enthält nur generische Satz-, Plot- und Prüfwerkzeuge. Projektspezifische Datenaudits, Tabellen und Diagramme müssen im Forschungsprojekt separat erzeugt werden. Der generische Build akzeptiert explizite Dokumentpfade und kann ohne Dataset oder Repository-Historie laufen. Die illustrative Figure in `figures.py` dient ausschließlich als Demo. Keine Veröffentlichung durch den lokalen Build. Siehe SKILL.md, DESIGN.md und qa/ für Regeln und Prüfgrenzen. PDF/A und Accessibility sind nicht zertifiziert.
