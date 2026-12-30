# Erzeugt feed.xml aus podcast.json. Aufruf im Hauptordner: python3 tools/feed.py
import json, os
from datetime import datetime
from email.utils import format_datetime
from zoneinfo import ZoneInfo
from xml.sax.saxutils import escape as x
B = "https://philippemettler.github.io/ki-ueberblick/"
def folge(f):
    d = format_datetime(datetime.fromisoformat(f["datum"]).replace(hour=6, tzinfo=ZoneInfo("Europe/Zurich")))
    t = "\n".join(f"{int(k['start'])//60}:{int(k['start'])%60:02d} {k['titel']}" + (f" ({k['urteil']}): {k['link']}" if k.get("urteil") else "") for k in f["kapitel"])
    return f"""<item><title>{x(f['titel'])}</title><description>{x('Woche vom ' + f['woche'] + '. Text von Claude, einer KI von Anthropic, gelesen von einer künstlichen Stimme.' + chr(10) + chr(10) + t)}</description>
<pubDate>{d}</pubDate><guid isPermaLink="false">{f['audio']}</guid><link>{B}</link><itunes:duration>{f['dauer']}</itunes:duration><itunes:explicit>false</itunes:explicit>
<enclosure url="{B}{f['audio']}" length="{os.path.getsize(f['audio'])}" type="audio/mpeg"/></item>"""
F = json.load(open("podcast.json"))["folgen"]
open("feed.xml", "w").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>KI-Überblick</title><link>{B}</link><language>de-ch</language><atom:link href="{B}feed.xml" rel="self" type="application/rss+xml"/>
<description>Die KI-Woche in rund zehn Minuten, mit Einordnung und Leseempfehlung. Schwerpunkt Schweiz und Europa. Text und Stimme sind mit KI erzeugt.</description>
<itunes:author>KI-Überblick</itunes:author><itunes:image href="{B}podcast-cover.png"/><itunes:category text="Technology"/><itunes:explicit>false</itunes:explicit><itunes:block>Yes</itunes:block>
{chr(10).join(map(folge, F))}
</channel></rss>
""")
print(len(F), "Folgen")
