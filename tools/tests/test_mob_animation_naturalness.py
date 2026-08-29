import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ANIMATION_FILES = (
    ROOT / "src/main/resources/assets/usless_mobs/animations/king_slime.animation.json",
    ROOT / "src/main/resources/assets/usless_mobs/animations/celestial_slime.animation.json",
    ROOT / "src/main/resources/assets/usless_mobs/animations/soul_endermite.animation.json",
    ROOT / "src/main/resources/assets/usless_mobs/animations/void_reaper.animation.json",
    ROOT / "src/main/mobs/endermite/resources/assets/usless_mobs/animations/corrupted_silverfish.animation.json",
)


def _vector(value):
    if isinstance(value, list):
        return tuple(float(component) for component in value)
    if isinstance(value, dict) and "vector" in value:
        return tuple(float(component) for component in value["vector"])
    return None


def _keyframes(channel):
    if not isinstance(channel, dict) or "vector" in channel:
        return []
    return sorted(
        ((float(time), _vector(value)) for time, value in channel.items()),
        key=lambda frame: frame[0],
    )


def _clips(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))["animations"]


def test_looping_mob_clips_close_every_animated_channel():
    for path in ANIMATION_FILES:
        for clip_name, clip in _clips(path).items():
            if clip.get("loop") is not True:
                continue
            for bone_name, bone in clip.get("bones", {}).items():
                for channel_name in ("position", "rotation", "scale"):
                    frames = _keyframes(bone.get(channel_name))
                    if len(frames) < 2:
                        continue
                    assert frames[-1][0] == float(clip["animation_length"]), (
                        path.name, clip_name, bone_name, channel_name, "end time"
                    )
                    assert frames[0][1] == frames[-1][1], (
                        path.name, clip_name, bone_name, channel_name, "loop seam"
                    )


def test_non_death_mob_actions_return_to_their_starting_pose():
    violations = []
    for path in ANIMATION_FILES:
        for clip_name, clip in _clips(path).items():
            if clip.get("loop") is True or clip_name.endswith(".death"):
                continue
            for bone_name, bone in clip.get("bones", {}).items():
                for channel_name in ("position", "rotation", "scale"):
                    frames = _keyframes(bone.get(channel_name))
                    if len(frames) < 2:
                        continue
                    if frames[-1][0] != float(clip["animation_length"]):
                        violations.append((path.name, clip_name, bone_name,
                                           channel_name, "end time"))
                    if frames[0][1] != frames[-1][1]:
                        violations.append((path.name, clip_name, bone_name,
                                           channel_name, frames[0][1], frames[-1][1]))
    assert not violations, "\n".join(map(str, violations))


def test_active_mob_controllers_blend_between_states():
    sources = (
        ROOT / "src/main/java/com/Momik/usless_mobs/entity/KingSlimeEntity.java",
        ROOT / "src/main/java/com/Momik/usless_mobs/entity/CelestialSlimeEntity.java",
        ROOT / "src/main/mobs/endermite/java/net/mysith/entity/SoulEndermite.java",
        ROOT / "src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java",
        ROOT / "src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java",
    )
    for path in sources:
        source = path.read_text(encoding="utf-8")
        transitions = [int(value) for value in re.findall(
            r'new AnimationController<>\(this, "[^"]+", (\d+),', source
        )]
        assert transitions, path.name
        assert min(transitions) >= 2, (path.name, transitions)
