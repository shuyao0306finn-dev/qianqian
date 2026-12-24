import hashlib
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent
WORKSPACE = ROOT.parent.parent


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def read_esp_image_chip_id(bin_path: pathlib.Path) -> int:
    data = bin_path.read_bytes()
    assert len(data) >= 24, f"Binary too small: {bin_path}"
    assert data[0] == 0xE9, f"Invalid ESP image magic 0x{data[0]:02x} in {bin_path}"
    chip_id = struct.unpack_from("<H", data, 12)[0]
    return chip_id


def main() -> int:
    # 1. Verify V31 crab_faces.h byte-exact match
    v31_src = WORKSPACE / "Antigravity协作" / "表情系统" / "v3.1_无白框" / "crab_faces.h"
    a78_faces = ROOT / "firmware" / "main" / "crab_faces.h"
    assert v31_src.exists() and a78_faces.exists(), "crab_faces.h missing"
    sha_v31 = sha256_file(v31_src)
    sha_a78 = sha256_file(a78_faces)
    assert sha_v31 == sha_a78, f"crab_faces.h mismatch: {sha_v31} != {sha_a78}"

    # 2. Verify A77-LOCAL-MICVOL-2 untouched
    a77_manifest = WORKSPACE / "Antigravity协作" / "电子接力_S76修复" / "artifacts" / "local" / "manifest.json"
    assert a77_manifest.exists(), "A77 manifest missing"
    a77_data = json.loads(a77_manifest.read_text(encoding="utf-8"))
    assert a77_data.get("firmware_id") == "A77-LOCAL-MICVOL-2", f"Unexpected A77 firmware_id: {a77_data.get('firmware_id')}"

    # 3. Verify compiled S2 & S3 binaries + ESP chip IDs
    expected_targets = {
        "esp32s2": 2,
        "esp32s3": 9,
    }
    manifest = {
        "project": "crab_face_link_a78",
        "v31_crab_faces_sha256": sha_a78,
        "targets": {},
    }
    for target, expected_chip in expected_targets.items():
        art_dir = ROOT / "artifacts" / target
        app_bin = art_dir / "crab_face_link_a78.bin"
        boot_bin = art_dir / "bootloader.bin"
        part_bin = art_dir / "partition-table.bin"
        flasher_json = art_dir / "flasher_args.json"
        for p in (app_bin, boot_bin, part_bin, flasher_json):
            assert p.exists(), f"Missing build artifact: {p}"
        app_chip = read_esp_image_chip_id(app_bin)
        boot_chip = read_esp_image_chip_id(boot_bin)
        assert app_chip == expected_chip, f"{target} app chip_id={app_chip}, expected {expected_chip}"
        assert boot_chip == expected_chip, f"{target} bootloader chip_id={boot_chip}, expected {expected_chip}"
        manifest["targets"][target] = {
            "chip_id": app_chip,
            "app_size_bytes": app_bin.stat().st_size,
            "app_sha256": sha256_file(app_bin),
            "bootloader_sha256": sha256_file(boot_bin),
            "partition_table_sha256": sha256_file(part_bin),
        }

    out_manifest = ROOT / "artifacts" / "manifest.json"
    out_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ARTIFACT_VERIFY_PASS crab_faces_sha256={sha_a78[:16]} s2_bytes={manifest['targets']['esp32s2']['app_size_bytes']} s3_bytes={manifest['targets']['esp32s3']['app_size_bytes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
