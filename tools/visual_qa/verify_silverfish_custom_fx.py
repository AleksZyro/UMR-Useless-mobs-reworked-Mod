"""Read back owned FX assets, encoded audio and packaged bytes; no client launch."""
from __future__ import annotations

import ctypes as ct
import hashlib
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

import build_silverfish_custom_fx as producer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.verify_release_jar import verify, project_version


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    output = ROOT / "output/silverfish-custom-fx-20261013"
    manifest = json.loads((output / "generated-assets.json").read_text())
    assert sha(Path(producer.__file__)) == manifest["producer_sha256"]
    jar = ROOT / "build/libs" / f"usless_mobs-{project_version()}.jar"
    verify(jar, project_version())
    library, dll_scope = producer.encoder()
    audio = []
    with zipfile.ZipFile(jar) as archive:
        for entry in manifest["assets"]:
            path = ROOT / entry["path"]
            assert sha(path) == entry["sha256"], str(path)
            resource = path.relative_to(ROOT / "src/main/resources").as_posix()
            assert archive.read(resource) == path.read_bytes(), resource
            if path.suffix != ".ogg":
                continue
            info = producer.Info()
            handle = library.sf_open(str(path).encode(), 0x10, ct.byref(info))
            assert handle, str(path)
            try:
                assert info.channels == 1 and info.samplerate == 44100
                assert info.frames == entry["frames"]
                samples = np.empty(info.frames, dtype=np.float32)
                assert library.sf_readf_float(handle, samples.ctypes.data_as(ct.POINTER(ct.c_float)),
                                              info.frames) == info.frames
            finally:
                assert library.sf_close(handle) == 0
            peak = float(np.max(np.abs(samples)))
            rms = float(np.sqrt(np.mean(samples ** 2)))
            assert np.isfinite(samples).all() and .1 < peak < .85 and .01 < rms < .4
            audio.append({"path": resource, "seconds": info.frames / 44100, "peak": peak, "rms": rms})
        for kind in producer.PROFILES:
            assert f"corrupted_silverfish_{kind}" in json.loads(archive.read("assets/usless_mobs/sounds.json"))
        for kind in ("shard", "spark", "rune", "pulse"):
            relative = f"assets/usless_mobs/particles/silverfish_{kind}.json"
            assert archive.read(relative) == (ROOT / "src/main/resources" / relative).read_bytes()

    before = json.loads((output / "before/sounds.json").read_text())
    after = json.loads((producer.ASSETS / "sounds.json").read_text())
    unrelated = lambda definitions: {k: v for k, v in definitions.items() if not k.startswith("corrupted_silverfish_")}
    assert unrelated(before) == unrelated(after), "An unrelated mob sound changed"
    expected = {f"corrupted_silverfish_{kind}" for kind in producer.PROFILES}
    assert {k for k in after if k.startswith("corrupted_silverfish_")} == expected
    assert len(audio) == 16
    result = {"asset_count": len(manifest["assets"]), "audio_decode_count": len(audio),
              "audio": audio, "jar_sha256": sha(jar), "unrelated_sound_definitions_unchanged": True,
              "client_restarted": False, "client_visual_and_audio_approval": "pending_user_restart",
              "gameplay_timing_approval": "server_tests_only"}
    path = output / "asset-readback.json"
    assert not path.exists(), "Keep earlier evidence; use a separate run for a new audit"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"CUSTOM_FX_READBACK_PASS assets={len(manifest['assets'])} decoded_ogg={len(audio)} jar={jar.name}")


if __name__ == "__main__":
    main()
