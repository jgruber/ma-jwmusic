# JW Music

A [Music Assistant](https://music-assistant.io) community provider that plays
the free music catalog published by jw.org — the publicly-available music the
site serves to any visitor, with no account required.

## What JW Music is

- **A public catalog provider.** It browses the music publications shown at
  [jw.org/en/library/music-songs](https://www.jw.org/en/library/music-songs/)
  and plays each track from the official MP3 URL the site serves on its
  public download pages. The provider talks to the same `pub-media` JSON
  endpoint the site's own download buttons use.
- **Read-only.** It reads the publicly-published catalog; it does not sync
  anything to jw.org, does not require a login, and does not upload data.
- **Zero-dependency.** All HTTP is done through Music Assistant's bundled
  `aiohttp`; no external Python packages are needed.

## What JW Music is not

- Not a replacement for the jw.org website or its official apps.
- Not an archive or mirror. Tracks are fetched on demand from jw.org's
  public CDN; if a publication is removed, it disappears from the provider
  the next time the catalog is refreshed.

## Requirements

- Music Assistant 2.11 or later (the server version this release is developed
  against is pinned in `pyproject.toml`).
- Outbound HTTPS access to `www.jw.org` and `b.jw-cdn.org`.

## Installing

### Through the Music Assistant community catalog (recommended, once admitted)

Open **Settings &rarr; Marketplace &rarr; Community catalog**, find **JW
Music**, click **Install**. The server downloads this repository, installs
its requirements (none), and registers the provider. Then add it under
**Settings &rarr; Music sources**.

### Developer mode (for contributors)

See `AGENTS.md` and the [provider template
docs](https://github.com/music-assistant/community-provider-template) for the
dev-container setup. JW Music follows the standard layout: `jwmusic/` holds
the provider, `tests/` holds the catalog's required file-level checks plus
boot tests that load the provider under a real Music Assistant server.

## Configuration

The provider has no mandatory configuration — no API keys, no tokens, no
accounts. It fetches the English-language catalog by default. If you want a
different language, open an issue — the `pub-media` endpoint supports every
language jw.org publishes in.

## Features

- Browse every top-level music publication from the music-songs page as an
  album: *"Sing Out Joyfully" to Jehovah* (and its Meetings, Vocals, and
  Instrumental variants), *Become Jehovah's Friend — Sing With Us*,
  *International Music*, *Original Songs*, *Become Jehovah's Friend —
  Original Songs*, the *Good News According to Jesus* soundtracks,
  *"Commit Your Way to Jehovah"*, *Sing to Jehovah* (and its New Songs and
  Chorus variants). The full list is in
  [`jwmusic/constants.py`](jwmusic/constants.py) — add a publication by
  adding one line.
- Full dynamic search across every album by title or category. The first
  search warms an in-memory cache in parallel; every call after that is
  served from cache until the 24-hour TTL expires.
- Direct MP3 playback from the official file URLs the API returns.

## Caveats

- jw.org occasionally restructures its publications page. When the
  `pub-media` endpoint changes, a provider update fixes it.
- The provider refreshes its catalog on demand and caches for 24 hours. If a
  new publication appears on jw.org, wait for the cache to expire (or
  restart the add-on) to see it.

## Credits

Built against the publicly-documented behaviour of jw.org's `pub-media`
endpoint. No external Python dependencies.

## License

Apache-2.0. See [LICENSE](LICENSE).
