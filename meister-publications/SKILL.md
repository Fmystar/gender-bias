---
name: meister-publications
description: Erstellt und prüft reproduzierbare wissenschaftliche MEISTER-PDFs, Research Notes, Research Protocols, Working Papers und Technical Reports.
metadata:
  version: "1.0.0"
  status: "design-review-draft"
---

# MEISTER Scientific Publication System

Lies DESIGN.md, README.md, die freigegebenen zentralen Design- und Writing-Regeln und die tatsächlichen Quellen, sofern zugänglich. Die Web-Designbasis ist 1.0.0. Der Print-Standard verwendet bewusst weißes Papier. Keine Änderung der Website oder Veröffentlichung ohne gesonderte Freigabe.

1. Bestimme Textsorte, tatsächlichen Status, Sprache, Autor, Datum und Datenstand. Protokoll und empirisches Manuskript getrennt halten. Ein Ergebnisdatei-Existenztest darf niemals den Forschungsstatus ändern. Keine erfundenen Ergebnisse, DOI, ORCID, Journalzugehörigkeit, Peer Review oder Versionen.
2. Prüfe Rohdaten und eingefrorenen Versuchsplan unabhängig. Verändere historische Daten und Protokolle nicht. Nutze exakte Werte für Berechnungen, runde ausschließlich bei der Anzeige. Kennzeichne fehlende Werte, Definitionen, Einheiten, Ausschlüsse und Limitierungen. Statistik nur, wenn methodisch gerechtfertigt.
3. Verwende die zentrale LaTeX-Paketstruktur und die Vorlage. A4, standardmäßig zweispaltig für kompakte Research Notes, optional einspaltig. Metadaten einmal in MeisterSetup und MeisterAbstract. Keine zusätzlichen Branding-Elemente. Nutze LuaLaTeX, die lokalen offiziellen Desktop-Fonts und Latin Modern Math. Ohne Fonts abbrechen oder den expliziten dokumentierten Fallback wählen. Keine Fontdateien im Übergabearchiv.
4. Übernimm die Original-SVG-Marke unverändert. Erzeuge PDF-Vektordiagramme aus tatsächlichen Daten mit meister.mplstyle und plotting.py. Datenreihen zusätzlich durch Formen oder Schraffuren unterscheiden, Beschriftungen mindestens 8 pt im Druck. Booktabs und siunitx für Tabellen.
5. Schreibregeln: keine Gedankenstriche als Satzzeichen oder Semikolons im neu formulierten Fließtext, keine Marketingfloskeln, keine unnötigen Stilkommentare. Fachliche Genauigkeit, tatsächliche Belege und Einschränkungen bewahren. Quellen und Zahlen prüfen. Bei redaktioneller Bearbeitung nur belegte neue Inhalte aufnehmen. Die vollständige zentrale WRITING_STYLE.md lesen, wenn verfügbar.
6. Baue alle relevanten PDFs, rendere jede Seite, prüfe Titel, Umbrüche, Wortabstände, Tabellen, Formeln, eingebettete Fonts und Metadaten, Links, Referenzen, fehlende Glyphen, Warnungen und Graustufen. Vergleiche Daten und vorherige Fassung. Reproduzierbarkeit dokumentieren. PDF/A und Accessibility nicht ohne Prüfung behaupten.
7. Liefere Quellen, PDFs, Diagrammquellen und QA mit bestanden/offen/blockiert/nicht anwendbar. Review-Branch oder lokaler Entwurf. Keine Freigabe, Veröffentlichung, kein Merge und kein Website-Write.

Integration nach Freigabe: In meister-editorial/SKILL.md unter Aufgaben die Zeile „Wissenschaftliche PDF-Publikationen | meister-publications/SKILL.md, DESIGN.md und README.md“ ergänzen. Das geplante Modul als vorhanden kennzeichnen. Keine Änderung an der zentralen Datei in diesem Auftrag.
