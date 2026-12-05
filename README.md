# Saturday 5 December 2026 — The World in One Image

One 1024x1024 poster summing up the world's news of Saturday 5 December
2026: 50 verified stories. The climax panel is the Fujian highway tunnel
fire (26 killed); the two big panels are the Reko Diq mine attack (30
hostages, 5 killed) and the blast at Russia's Sarov nuclear research
centre (5 dead, no radiation leak). A numbers strip, a UTC timeline of
the day, three region columns and a markets footer complete the day.

Every story on the poster happened, or was first reported, on 5 December
2026, checked against the day's reporting (BBC, Reuters, The Guardian,
NYT, Al Jazeera, Le Monde and the day summary at horizonapp.link).
See SOURCES.md for the full story list.

## Run

Pure Python 3 standard library — no dependencies, no network:

    MAKEFUN_OUTPUT_DIR=out python3 main.py

Writes `out/entry.png`. Two runs write byte-identical files.
