"""Read-only 2D landmark measurements, never a model-quality verdict (stdlib)."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


class InputError(ValueError):
    pass


def number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{label}: expected a finite number")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        raise InputError(f"{label}: expected a finite number")
    return value


def pair(value, label):
    if not isinstance(value, list) or len(value) != 2:
        raise InputError(f"{label}: expected [x,y]")
    return [number(v, label) for v in value]


def object_value(value, label):
    if not isinstance(value, dict):
        raise InputError(f"{label}: expected an object")
    return value


def png_record(record, base, label):
    record = object_value(record, label)
    path_value = record.get("path")
    if not isinstance(path_value, str) or not path_value.strip():
        raise InputError(f"{label}.path: required")
    path = (base / path_value).resolve()
    # Inspect the PNG header only; this is not a full image decoder.
    with path.open("rb") as stream:
        header = stream.read(24)
        stream.seek(0)
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if (len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n"
            or header[8:16] != b"\x00\x00\x00\rIHDR"):
        raise InputError(f"{label}: expected a PNG IHDR header")
    size = list(struct.unpack(">II", header[16:24]))
    declared = record.get("size")
    if (not isinstance(declared, list) or len(declared) != 2
            or any(type(v) is not int or v <= 0 for v in declared)
            or declared != size):
        raise InputError(f"{label}.size: does not match PNG header {size}")
    expected = record.get("sha256")
    if not isinstance(expected, str) or expected.lower() != digest:
        raise InputError(f"{label}.sha256: source changed or hash missing")
    points = object_value(record.get("points"), f"{label}.points")
    validated = {}
    for name, point in points.items():
        if not isinstance(name, str) or not name.strip():
            raise InputError(f"{label}: empty landmark name")
        x, y = pair(point, f"{label}.{name}")
        if not 0 <= x < size[0] or not 0 <= y < size[1]:
            raise InputError(f"{label}.{name}: point outside image")
        validated[name] = (x, y)
    return {"path": str(path), "sha256": digest, "size": size}, validated


def noncollinear(points):
    # Cross products scaled to image coordinates; round-off only, not a quality tolerance.
    origin = points[0]
    scale = max(1.0, *(abs(v) for p in points for v in p))
    vectors = [((p[0]-origin[0])/scale, (p[1]-origin[1])/scale) for p in points[1:]]
    return any(abs(a[0]*b[1]-a[1]*b[0]) > 1e-12
               for i, a in enumerate(vectors) for b in vectors[i+1:])


def compare(data, base):
    data = object_value(data, "input")
    ref_info, ref = png_record(data.get("reference"), base, "reference")
    cand_info, cand = png_record(data.get("candidate"), base, "candidate")
    registration = object_value(data.get("registration"), "registration")
    if set(registration) != {"scale", "translation"}:
        raise InputError("registration supports only one scale and translation; no warps")
    scale = number(registration["scale"], "scale")
    if scale <= 0:
        raise InputError("scale must be positive")
    tx, ty = pair(registration["translation"], "translation")
    height = number(data.get("reference_height_px"), "reference_height_px")
    if not 0 < height <= ref_info["size"][1]:
        raise InputError("reference_height_px must be positive and within canvas height")
    uncertainty = number(data.get("marking_uncertainty_px"), "marking_uncertainty_px")
    if uncertainty < 0:
        raise InputError("marking_uncertainty_px must be nonnegative")
    shared = sorted(ref.keys() & cand.keys())
    if len(shared) < 3 or not noncollinear([ref[k] for k in shared]):
        raise InputError("need at least three shared, non-collinear reference landmarks")
    alignment = object_value(data.get("alignment"), "alignment")
    evidence = alignment.get("evidence")
    report = {"quality_approved": False, "reference": ref_info, "candidate": cand_info,
              "unmatched_reference": sorted(ref.keys()-cand.keys()),
              "unmatched_candidate": sorted(cand.keys()-ref.keys()),
              "alignment": {"camera_verified": alignment.get("camera_verified") is True,
                            "pose_verified": alignment.get("pose_verified") is True,
                            "evidence": evidence if isinstance(evidence, str) else ""}}
    if (alignment.get("camera_verified") is not True
            or alignment.get("pose_verified") is not True
            or not isinstance(evidence, str) or not evidence.strip()):
        return 3, dict(report, status="alignment_unverified",
                       limitation="No measurements: comparable camera and pose need inspection evidence.")
    errors = []
    measurements = {}
    for name in shared:
        dx = number(cand[name][0]*scale+tx-ref[name][0], f"{name}.dx")
        dy = number(cand[name][1]*scale+ty-ref[name][1], f"{name}.dy")
        distance = number(math.hypot(dx, dy), f"{name}.error")
        relative = number(distance/height, f"{name}.relative_error")
        errors.append(distance)
        measurements[name] = {"dx_px": dx, "dy_px": dy, "error_px": distance,
                              "error_subject_heights": relative,
                              "above_marking_uncertainty": distance > uncertainty}
    # Scaled RMS avoids overflow in squared large errors.
    peak = max(errors)
    rms = peak*math.sqrt(sum((e/peak)**2 for e in errors)/len(errors)) if peak else 0.0
    return 0, dict(report, status="measured_not_approved", registration=registration,
                   marking_uncertainty_px=uncertainty, landmarks=measurements,
                   rms_error_px=rms, reference_height_px=height,
                   limitation="Manual landmark errors only; alignment declarations not independently verified. No silhouette, 3D, rig or aesthetic certification.")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        if len(args) != 1:
            raise InputError("usage: compare_landmarks.py annotations.json")
        path = Path(args[0]).resolve()
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        status, report = compare(data, path.parent)
    except (ValueError, OSError, OverflowError) as exc:
        status, report = 2, {"status": "invalid_input", "quality_approved": False, "error": str(exc)}
    print(json.dumps(report, indent=2, allow_nan=False))
    return status


if __name__ == "__main__":
    sys.exit(main())
