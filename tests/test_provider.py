"""Tests of the provider, loaded by a real server."""

from music_assistant_models.enums import MediaType, ProviderTier
from music_assistant_models.media_items import Track

from music_assistant.mass import MusicAssistant
from music_assistant.models.music_provider import MusicProvider
from tests import DOMAIN


async def test_provider_loads(mass: MusicAssistant) -> None:
    """The server loads the provider from this repository as a community provider."""
    assert mass.get_provider_manifest(DOMAIN).tier == ProviderTier.COMMUNITY


async def test_search_and_stream(mass: MusicAssistant) -> None:
    """An added provider finds a track and streams its audio.

    JW Music serves a real public catalog from jw.org — the exact track
    that tops a given search is a function of the live catalog, so verify
    shape and that bytes arrive rather than identity.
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
    audio = provider.get_audio_stream(details)
    chunk = await anext(audio)
    await audio.aclose()
    assert len(chunk) > 0, "first audio chunk was empty"
