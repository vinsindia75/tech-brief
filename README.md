# Vinay's Personal Brief

A short personal daily podcast of public news (currently AI), generated each weekday morning by Claude and read by a local text-to-speech voice (Kokoro, "Bella").

**Subscribe:** add this feed URL in your podcast app ("add by URL"):

```
https://raw.githubusercontent.com/vinsindia75/tech-brief/main/feed.xml
```

Contents are public news only — no personal data. The feed sets `itunes:block` so it isn't listed in podcast directories.

## How it updates

Each run adds an episode with:

```
python3 publish.py episode.mp3 YYYY-MM-DD "Personal brief – Friday 11 December 2026" "Short description"
```

`publish.py` copies the MP3 to `episodes/`, keeps the newest 14 episodes, and rewrites `feed.xml`. Old episodes are removed from the latest version, though they remain in git history.
