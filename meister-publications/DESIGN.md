# MEISTER Scientific Publication System 1.0.0

Gestalterisch freigegeben am 23.12.2026 (Nutzerfreigabe nach Prüfung durch den MEISTER Design-Chat). Abgeleitet aus Designbasis 1.0.0 (privater Referenzstand main/dd7d330d46dd025a317bab7cda347f0d78e7f9a5). Keine neue Marke. Die privaten Manuals selbst werden nicht in dieses öffentliche Forschungsrepository kopiert.

## Print-Raster und Typografie

A4, 11 pt Klassenbasis, 1.08 Zeilenstreckung, 19 mm horizontal, 21 mm oben und 19 mm unten, 8 mm Spaltengasse. Vollbreite Titelsektion ohne zusätzliche Titelseite. 25/29 pt Inter Bold Titel, 13/16 Inter Untertitel, Source Serif 4 Fließtext und 10.5/13 Abstract. Abschnittshierarchie 13/16 und 11/14 Inter. Literatur 9/11.4, Tabellen 9/11, Abbildungslegenden 9/11. IBM Plex Mono für technische Kennungen. Latin Modern Math für mathematische Notation. Eine Seite mit 11 pt LaTeX-Klassenbasis verwendet effektiv ungefähr 10.95 pt. Einspaltig durch Weglassen von twocolumn.

## Farbe und Marke

| Rolle | Wert |
|---|---|
| Paper | #FFFFFF (absichtliche Print-Abweichung vom Webpapier) |
| Ink | #191A1C |
| Graphite | #414447 |
| Muted | #64666A |
| Line | #D6D5CF |
| Purple | #8566B0 |
| Deep Purple | #684493 |
| Teal | #398879 |
| Blue | #5079AC |
| Ochre | #A67428 |

Kanonisches horizontales Logo, 34 mm auf erster Seite, 27 mm in Folgekopfzeilen. Die typografische Wortmarke ist bereits Teil des Lockups. Kein doppelter Schriftzug, keine Icons, keine künstlichen Bereichsnummern. Website einmal bei Autor. Typ, Datum, optionale Version, Status, DOI und ORCID aus derselben Metadatenstruktur wie PDF-Information. DOI und ORCID sind bei Vorliegen anklickbar im Autorenbereich. Versionsangabe und Status stehen gemeinsam im Publikationskopf. Publikationstyp neutral in 1.0.0. Keine falsche Publikationsfreigabe.

## Datenvisualisierung und Tabellen

Matplotlib 1:1 zur Druckbreite in Zoll (172/25.4 bei Vollbreite). Inter 8.5–10 pt, PDF Type 42, SVG Text, klare Nullachse, ruhige Gitternetzlinien. Keine Datenänderung durch Gestaltung. Kreis/Quadrat für Repetitionen, Schraffur bzw. offene Marker für Kohorten. Schwarzweiß-Ansicht prüfen. Booktabs, keine vertikalen Linien, dezimal ausgerichtete numerische Spalten, konsistente Rundung: Dezimal Half-up auf zwei Stellen aus exakten Werten. Echte Null bleibt 0.00, fehlend als --. Tabellenüberschrift oberhalb, Abbildungsbeschreibung unterhalb. Im Text auf jede Abbildung verweisen.

## Fallback und Freigabe

Explizite Paketoption fallback nutzt TeX Gyre Pagella/Heros und Latin Modern Mono, Diagramme DejaVu Sans. Kein stiller Wechsel. Fallback erfordert erneute Sichtprüfung und ist nicht der kanonische Satz. Nicht automatisch auf drei Seiten zwingen. Kurze Schlussseiten zuerst durch sachlich vollständige Redaktionsstraffung und sinnvolle Float-Positionen optimieren, nie durch verkleinerte Typografie. Englisch ist Standard, Deutsch über Paketoption german mit lokalisierten Labels, Babel, Dezimalkomma und PDF-Sprache. Autor, Datum und Status sind dokumentbezogen. Die Systemversion bezeichnet die Gestaltung, nicht Manuskriptversion oder Publikationsnummer.
