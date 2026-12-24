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


def read_esp_chip_id(path: pathlib.Path) -> int:
    data = path.read_bytes()
    assert len(data) >= 24 and data[0] == 0xE9, f"Invalid ESP image: {path}"
    return struct.unpack_from("<H", data, 12)[0]


def main() -> int:
    art_dir = ROOT / "artifacts" / "esp32s3_cloud"
    app_bin = art_dir / "xiaozhi.bin"
    boot_bin = art_dir / "bootloader.bin"
    part_bin = art_dir / "partition-table.bin"
    ota_bin = art_dir / "ota_data_initial.bin"
    assets_bin = art_dir / "generated_assets.bin"
    flasher_json = art_dir / "flasher_args.json"

    for p in (app_bin, boot_bin, part_bin, ota_bin, flasher_json):
        assert p.exists(), f"Missing artifact: {p}"

    assert read_esp_chip_id(app_bin) == 9, "xiaozhi.bin chip_id != 9 (esp32s3)"
    assert read_esp_chip_id(boot_bin) == 9, "bootloader.bin chip_id != 9 (esp32s3)"
    assert app_bin.stat().st_size <= 0x3F0000, f"xiaozhi.bin exceeds ota_0 0x3f0000: {app_bin.stat().st_size}"
    assert assets_bin.exists(), "generated_assets.bin missing"
    assert assets_bin.stat().st_size <= 8 * 1024 * 1024, f"generated_assets.bin exceeds 8MB assets partition: {assets_bin.stat().st_size}"

    # Verify frozen baselines inside A79 source match canonical SHA256
    faces_sha = sha256_file(ROOT / "source" / "main" / "crab" / "crab_faces.h")
    sfx_sha = sha256_file(ROOT / "source" / "main" / "audio" / "crab_sfx.h")
    assert faces_sha == "50AF97DB0C4669BFEA69B25E7BCD0E5B2C7A660D61D47FE6618D2C6E04E79ECB", f"faces sha mismatch: {faces_sha}"
    assert sfx_sha == "C32F459280EE2A258101CEB0F4D2C2B770B358914D07463EA74D8753A359C3C2", f"sfx sha mismatch: {sfx_sha}"

    # Verify sdkconfig safety rails: ESP_BOX_LITE, OTA_URL="", USE_CUSTOM_WAKE_WORD=y, "ni hao qian qian", threshold=25
    sdk_text = (ROOT / "source" / "sdkconfig").read_text(encoding="utf-8", errors="ignore")
    assert "CONFIG_BOARD_TYPE_ESP_BOX_LITE=y" in sdk_text
    assert 'CONFIG_OTA_URL=""' in sdk_text
    assert "CONFIG_USE_CUSTOM_WAKE_WORD=y" in sdk_text
    assert 'CONFIG_CUSTOM_WAKE_WORD="ni hao qian qian"' in sdk_text
    assert "CONFIG_CUSTOM_WAKE_WORD_THRESHOLD=25" in sdk_text

    # Verify A77 and A78 untouched
    a77_m = json.loads((WORKSPACE / "Antigravity协作" / "电子接力_S76修复" / "artifacts" / "local" / "manifest.json").read_text(encoding="utf-8"))
    assert a77_m.get("firmware_id") == "A77-LOCAL-MICVOL-2"
    a78_m = json.loads((WORKSPACE / "Antigravity协作" / "双板表情联动_A78" / "artifacts" / "manifest.json").read_text(encoding="utf-8"))
    assert a78_m.get("project") == "crab_face_link_a78"

    manifest = {
        "firmware_id": "A79-CLOUD-PREVIEW-1",
        "target": "esp32s3",
        "board": "esp-box-lite",
        "local_audio_test": False,
        "ota_url": "",
        "no_auto_updates": True,
        "wake_word": "ni hao qian qian",
        "wake_word_threshold_pct": 25,
        "uart1_tx": 9,
        "uart1_rx": 10,
        "crab_faces_sha256": faces_sha,
        "crab_sfx_sha256": sfx_sha,
        "hardware_tested": False,
        "images": {
            "bootloader.bin": {"size": boot_bin.stat().st_size, "sha256": sha256_file(boot_bin)},
            "partition-table.bin": {"size": part_bin.stat().st_size, "sha256": sha256_file(part_bin)},
            "ota_data_initial.bin": {"size": ota_bin.stat().st_size, "sha256": sha256_file(ota_bin)},
            "xiaozhi.bin": {"size": app_bin.stat().st_size, "sha256": sha256_file(app_bin)},
        },
    }
    if assets_bin.exists():
        manifest["images"]["generated_assets.bin"] = {
            "size": assets_bin.stat().st_size,
            "sha256": sha256_file(assets_bin),
        }

    out = ROOT / "artifacts" / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"A79_ARTIFACT_VERIFY_PASS xiaozhi_bytes={app_bin.stat().st_size} assets_present={assets_bin.exists()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
