import pytest


@pytest.fixture(autouse=True)
def _media_in_tmp(settings, tmp_path):
    """Uploaded files go to a throwaway folder, never the real media/ directory."""
    settings.MEDIA_ROOT = tmp_path / "media"
