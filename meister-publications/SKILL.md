---
name: meister-publications
description: Erstellt und prüft reproduzierbare wissenschaftliche MEISTER-PDFs, Research Notes, Research Protocols, Working Papers und Technical Reports.
metadata:
  version: "1.0.0"
  status: "design-approved"
  date: "2026-12-23"
  design-baseline: "1.0.0"
---

# MEISTER Scientific Publication System

Lies DESIGN.md, README.md, die freigegebenen zentralen Design- und Writing-Regeln und die tatsächlichen Quellen, sofern zugänglich. Die Web-Designbasis ist 1.0.0. Der Print-Standard verwendet bewusst weißes Papier. Keine Änderung der Website oder Veröffentlichung ohne gesonderte Freigabe.

1. Bestimme Textsorte, tatsächlichen Status, Sprache, Autor, Datum und Datenstand. Protokoll und empirisches Manuskript getrennt halten. Ein Ergebnisdatei-Existenztest darf niemals den Forschungsstatus ändern. Keine erfundenen Ergebnisse, DOI, ORCID, Journalzugehörigkeit, Peer Review oder Versionen.
2. Prüfe Rohdaten und eingefrorenen Versuchsplan unabhängig. Verändere historische Daten und Protokolle nicht. Nutze exakte Werte für Berechnungen, runde ausschließlich bei der Anzeige. Kennzeichne fehlende Werte, Definitionen, Einheiten, Ausschlüsse und Limitierungen. Statistik nur, wenn methodisch gerechtfertigt.
3. Wähle Englisch (Standard) oder Deutsch mit `\usepackage[german]{meister-paper}`. Überschriften, Abstractlabel, Dezimalkomma und PDF-Sprache folgen der Sprachwahl. Publikationstypen bleiben kanonisch. Autor, Datum, Status und Belege ausdrücklich festlegen. Verwende die zentrale LaTeX-Paketstruktur und die Vorlage. A4, standardmäßig zweispaltig für kompakte Research Notes, optional einspaltig. Metadaten einmal in MeisterSetup und MeisterAbstract. Keine zusätzlichen Branding-Elemente. Nutze LuaLaTeX, die lokalen offiziellen Desktop-Fonts und Latin Modern Math. Ohne Fonts abbrechen oder den expliziten dokumentierten Fallback wählen. Keine Fontdateien im Übergabearchiv.
4. Übernimm die Original-SVG-Marke unverändert. Erzeuge PDF-Vektordiagramme aus tatsächlichen Daten mit meister.mplstyle und plotting.py. Datenreihen zusätzlich durch Formen oder Schraffuren unterscheiden, Beschriftungen mindestens 8 pt im Druck. Booktabs und siunitx für Tabellen.
5. Schreibregeln: keine Gedankenstriche als Satzzeichen oder Semikolons im neu formulierten Fließtext, keine Marketingfloskeln, keine unnötigen Stilkommentare. Fachliche Genauigkeit, tatsächliche Belege und Einschränkungen bewahren. Quellen und Zahlen prüfen. Bei redaktioneller Bearbeitung nur belegte neue Inhalte aufnehmen. Die vollständige zentrale WRITING_STYLE.md lesen, wenn verfügbar.
6. Baue alle relevanten PDFs, rendere jede Seite, prüfe Titel, Umbrüche, Wortabstände, Tabellen, Formeln, eingebettete Fonts und Metadaten, Links, Referenzen, fehlende Glyphen, Warnungen und Graustufen. Vergleiche Daten und vorherige Fassung. Reproduzierbarkeit dokumentieren. PDF/A und Accessibility nicht ohne Prüfung behaupten.
7. Liefere Quellen, PDFs, Diagrammquellen und QA mit bestanden/offen/blockiert/nicht anwendbar. Gestaltung 1.0.0 ist freigegeben; fachliche Freigabe und Veröffentlichung bleiben dokumentbezogene Entscheidungen des Nutzers. Keine automatische Publikation oder Website-Änderung.

Der zentrale Editorial Skill verweist auf dieses Modul. Der portable Kern enthält keine projektspezifische Auswertung. Forschungsdaten, Audits und Ergebnisgrafiken liegen im jeweiligen Forschungsrepository. Baue mit `python meister-publications/build.py --document NAME=PFAD` oder prüfe die unabhängigen Beispiele ohne Argumente. Siehe README.md.
