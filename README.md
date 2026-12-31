# AI-Update

Wöchentliche KI-Meldungen auf Deutsch mit Podcast. Zusammenfassungen, Einordnungen und Podcasttexte schreibt Claude, eine KI von Anthropic; die Stimme ist künstlich. Massgebend sind die verlinkten Quellen.

- `index.html` Seite, `news.json` Meldungen, `podcast.json` Folgen mit Kapiteln und Text
- `en.json`, `it.json` Übersetzungen; fehlt ein Text, erscheint er auf Deutsch. Direktlinks: `?lang=en`, `?lang=it`
- `feed.xml` Podcast-Feed, erzeugt mit `python3 tools/feed.py`
- `tools/archiv.py` behält die 5 neuesten Wochen und prüft die Dateien
- `tools/vertonen.py` macht aus einem Text eine Folge (Piper, Stimme «Thorsten», CC0)
- Veröffentlicht über GitHub Pages: Branch `main`, Hauptordner
