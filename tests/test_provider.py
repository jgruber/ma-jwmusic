"""Tests of the provider, loaded by a real server."""

import pytest
from music_assistant_models.enums import MediaType, ProviderTier, StreamType
from music_assistant_models.errors import MediaNotFoundError
from music_assistant_models.media_items import Artist, Track

from music_assistant.mass import MusicAssistant
from music_assistant.models.music_provider import MusicProvider
from tests import DOMAIN


async def test_provider_loads(mass: MusicAssistant) -> None:
    """The server loads the provider from this repository as a community provider."""
    assert mass.get_provider_manifest(DOMAIN).tier == ProviderTier.COMMUNITY


async def test_search_and_stream(mass: MusicAssistant) -> None:
    """
    An added provider finds a track and resolves it to a fetchable HTTP URL.

    JW Music serves a real public catalog from jw.org — the exact track
    that tops a given search is a function of the live catalog, so verify
    shape rather than identity. The provider returns StreamDetails with
    stream_type=HTTP, so audio playback is delegated to MA's HTTP streamer
    (not to the provider's own get_audio_stream, which the HTTP path
    does not need and does not implement); the test asserts that the
    resolved URL actually serves bytes.
    """
    step = await mass.config.setup_provider(DOMAIN)
    assert step.result is not None
    provider = mass.get_provider(step.result["instance_id"])
    assert isinstance(provider, MusicProvider)

    # "jehovah" matches tracks across most JW Music publications.
    result = await provider.search("jehovah", [MediaType.TRACK])
    assert result.tracks, "search for 'jehovah' returned no tracks"
    track = result.tracks[0]
    assert isinstance(track, Track)

    details = await provider.get_stream_details(track.item_id, MediaType.TRACK)
    assert details.stream_type is StreamType.HTTP
    # StreamDetails.path is str | list[MultiPartPath]; StreamType.HTTP always
    # resolves to a single str URL (multi-part is a different stream_type).
    assert isinstance(details.path, str)
    assert details.path, "resolved StreamDetails had no URL"

    async with mass.http_session.get(details.path) as response:
        response.raise_for_status()
        chunk = await response.content.read(1024)
    assert len(chunk) > 0, "HTTP fetch of the stream URL returned no bytes"


async def test_get_artist_returns_publisher(mass: MusicAssistant) -> None:
    """
    Opening the publisher artist card does not raise ``NotImplementedError``.

    Every album and track this provider emits lists a single publisher
    artist with ``item_id=self.domain``. MA's artist-detail path calls
    ``provider.get_artist`` unconditionally, so a missing override surfaces
    as an error toast in the UI. Also assert the unknown-id path raises
    ``MediaNotFoundError`` (which MA suppresses to "not found") rather than
    falling through to ``NotImplementedError``.
    """
    step = await mass.config.setup_provider(DOMAIN)
    assert step.result is not None
    provider = mass.get_provider(step.result["instance_id"])
    assert isinstance(provider, MusicProvider)

    artist = await provider.get_artist(provider.domain)
    assert isinstance(artist, Artist)
    assert artist.item_id == provider.domain

    with pytest.raises(MediaNotFoundError):
        await provider.get_artist("some-other-id")


async def test_search_includes_publisher_artist(mass: MusicAssistant) -> None:
    """
    A query that matches the publisher surfaces the artist card.

    Every track and album lists one artist — the publisher. Before this
    was added to ``search()``, a query like "Jehovah" returned only
    albums and tracks; the artist tab in the UI stayed empty for this
    provider while the other JW provider populated it. A query that does
    not match the publisher must still return no artist.
    """
    step = await mass.config.setup_provider(DOMAIN)
    assert step.result is not None
    provider = mass.get_provider(step.result["instance_id"])
    assert isinstance(provider, MusicProvider)

    hit = await provider.search("jehovah", [MediaType.ARTIST])
    assert len(hit.artists) == 1
    assert isinstance(hit.artists[0], Artist)

    miss = await provider.search("xyzzynothing", [MediaType.ARTIST])
    assert not miss.artists
