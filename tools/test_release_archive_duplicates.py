import warnings
import zipfile

import pytest

from tools.verify_release_jar import required_entries, verify


def test_duplicate_archive_entries_are_rejected(tmp_path):
    jar = tmp_path / "release.jar"
    with zipfile.ZipFile(jar, "w") as archive:
        for entry in sorted(required_entries()):
            archive.writestr(entry, 'version = "1.0.0"' if entry == "META-INF/mods.toml" else "")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            archive.writestr("META-INF/mods.toml", 'version = "1.0.0"')

    with pytest.raises(ValueError, match="duplicate archive entries"):
        verify(jar, "1.0.0")
