"""Safe unified firmware verifier & flasher for Qianqian S3/S2 interaction track.

Default mode is strictly OFFLINE VERIFICATION (zero serial port imports or hardware access).
Actual flashing requires --execute, --target, --port, and interactive typed confirmation.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import struct
import subprocess
import sys
from typing import Any, Dict, List, Tuple

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_WORKSPACE = HERE.parent.parent
DEFAULT_PLAN = HERE / "a80_flash_plan.json"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def read_esp_chip_id(path: pathlib.Path) -> int:
    data = path.read_bytes()
    if len(data) < 24 or data[0] != 0xE9:
        raise ValueError(f"Invalid ESP image header (magic != 0xE9): {path}")
    return struct.unpack_from("<H", data, 12)[0]


def verify_profile(
    profile_name: str,
    profile: Dict[str, Any],
    workspace_root: pathlib.Path,
) -> Tuple[bool, List[str], List[Tuple[str, pathlib.Path]]]:
    errors: List[str] = []
    resolved: List[Tuple[str, pathlib.Path]] = []
    spans: List[Tuple[int, int, str]] = []

    expected_chip_id = int(profile["chip_id"])
    images = profile.get("images", [])
    if not images:
        return False, [f"{profile_name}: empty image list"], []

    for img in images:
        name = img["name"]
        offset_str = img["offset"]
        offset = int(offset_str, 16)
        rel_path = img["path"]
        full_path = workspace_root / rel_path
        if not full_path.exists():
            errors.append(f"{profile_name}/{name}: missing file {rel_path}")
            continue

        actual_size = full_path.stat().st_size
        expected_size = int(img["size"])
        if actual_size != expected_size:
            errors.append(f"{profile_name}/{name}: size mismatch {actual_size} != {expected_size}")

        max_part = img.get("max_partition_bytes")
        if max_part is not None and actual_size > int(max_part):
            errors.append(f"{profile_name}/{name}: size {actual_size} exceeds partition {max_part}")

        actual_sha = sha256_file(full_path)
        expected_sha = str(img["sha256"]).upper()
        if actual_sha != expected_sha:
            errors.append(f"{profile_name}/{name}: sha256 mismatch {actual_sha} != {expected_sha}")

        if img.get("check_esp_header", False):
            try:
                cid = read_esp_chip_id(full_path)
                if cid != expected_chip_id:
                    errors.append(f"{profile_name}/{name}: chip_id {cid} != expected {expected_chip_id}")
            except ValueError as exc:
                errors.append(f"{profile_name}/{name}: {exc}")

        end = offset + actual_size
        spans.append((offset, end, name))
        resolved.append((offset_str, full_path))

    # Verify strictly non-overlapping flash spans
    spans.sort(key=lambda x: x[0])
    for i in range(1, len(spans)):
        prev_start, prev_end, prev_name = spans[i - 1]
        cur_start, _, cur_name = spans[i]
        if cur_start < prev_end:
            errors.append(
                f"{profile_name}: flash overlap {prev_name} [0x{prev_start:x}..0x{prev_end:x}) "
                f"with {cur_name} @ 0x{cur_start:x}"
            )

    return len(errors) == 0, errors, resolved


def build_esptool_commands(
    python_exe: pathlib.Path,
    profile: Dict[str, Any],
    port: str,
    resolved: List[Tuple[str, pathlib.Path]],
) -> Tuple[List[str], List[str]]:
    chip = profile["chip"]
    is_s2 = chip == "esp32s2"
    if is_s2:
        # ESP32-S2 native USB-OTG (303A:0002) re-enumerates / drops port on close after stub upload;
        # verify VID:PID=303A:0002 in Python and run a single esptool write_flash invocation (which verifies chip=esp32s2).
        probe_cmd = []
    else:
        probe_cmd = [
            str(python_exe),
            "-m",
            "esptool",
            "--chip",
            chip,
            "--port",
            port,
            "chip_id",
        ]

    write_cmd = [
        str(python_exe),
        "-m",
        "esptool",
        "--chip",
        chip,
        "--port",
        port,
        "--baud",
        "115200" if is_s2 else str(profile["baud"]),
        "--before",
        "default_reset",
        "--after",
        "no_reset_stub" if is_s2 else "hard_reset",
        "write_flash",
        "-z",
        "--flash_mode",
        str(profile["flash_mode"]),
        "--flash_freq",
        str(profile["flash_freq"]),
        "--flash_size",
        str(profile["flash_size"]),
    ]
    for offset_str, path in resolved:
        write_cmd.extend([offset_str, str(path)])
    return probe_cmd, write_cmd


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A80 unified firmware verifier and safe flasher")
    parser.add_argument("--plan", type=pathlib.Path, default=DEFAULT_PLAN)
    parser.add_argument("--workspace", type=pathlib.Path, default=DEFAULT_WORKSPACE)
    parser.add_argument("--target", default="all", help="all | a80-s3 | a78-s2 | a77-s3-recover | v31-s2-recover")
    parser.add_argument("--port", default="", help="COM port (required only with --execute)")
    parser.add_argument("--execute", action="store_true", help="Actually flash hardware (requires --target != all and --port)")
    args = parser.parse_args(argv)

    plan_data = json.loads(args.plan.read_text(encoding="utf-8"))
    profiles: Dict[str, Any] = plan_data["profiles"]

    if args.target == "all":
        if args.execute:
            print("ERROR: --execute requires a single explicit --target (not 'all')", file=sys.stderr)
            return 2
        selected = list(profiles.keys())
    else:
        if args.target not in profiles:
            print(f"ERROR: unknown target '{args.target}'. Valid: {', '.join(profiles.keys())}", file=sys.stderr)
            return 2
        selected = [args.target]

    all_ok = True
    verified_map: Dict[str, List[Tuple[str, pathlib.Path]]] = {}
    for name in selected:
        ok, errs, resolved = verify_profile(name, profiles[name], args.workspace)
        if not ok:
            all_ok = False
            for e in errs:
                print(f"VERIFY_FAIL: {e}", file=sys.stderr)
        else:
            verified_map[name] = resolved
            print(
                f"VERIFY_OK target={name} firmware_id={profiles[name]['firmware_id']} "
                f"chip={profiles[name]['chip']} images={len(resolved)}"
            )

    if not all_ok:
        return 1

    if not args.execute:
        print(f"OFFLINE_PLAN_VERIFY_PASS targets={len(selected)} device_access=false")
        return 0

    # Execute path: strict port & interactive confirmation gates
    if not args.port.strip():
        print("ERROR: --execute requires explicit --port (e.g. COM7)", file=sys.stderr)
        return 2

    target = selected[0]
    profile = profiles[target]
    port = args.port.strip().upper()
    idf_python = args.workspace / "嵌入式开发" / "点点" / ".tools" / "idf-venv" / "Scripts" / "python.exe"
    if not idf_python.exists():
        print(f"ERROR: locked esptool python not found: {idf_python}", file=sys.stderr)
        return 2

    print(f"=== READY TO FLASH {profile['firmware_id']} ({profile['chip']}) ON {port} ===")
    print(f"SAFETY: {profile['safety_notice']}")
    confirm = input(f"Confirm physical board/USB matches {profile['chip']} and type {port} to continue: ").strip().upper()
    if confirm != port:
        print("ABORTED: confirmation mismatch; zero bytes written.")
        return 3

    probe_cmd, write_cmd = build_esptool_commands(idf_python, profile, port, verified_map[target])
    logs_dir = HERE / "upload-logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    probe_rc = 0
    if profile["chip"] == "esp32s2":
        from serial.tools import list_ports

        dev = next((p for p in list_ports.comports() if p.device.upper() == port), None)
        if dev is None:
            print(f"PROBE_FAILED: port {port} not found; re-enter S2 download mode (hold 0 + tap RST) and recheck Device Manager.", file=sys.stderr)
            return 1
        probe_info = f"device={dev.device} description={dev.description} hwid={dev.hwid} vid={dev.vid} pid={dev.pid}\n"
        (logs_dir / f"{stamp}_{target}.probe.log").write_text(probe_info, encoding="utf-8")
        if (dev.vid, dev.pid) != (0x303A, 0x0002):
            print(
                f"PROBE_FAILED: {port} is VID:PID={dev.vid}:{dev.pid}, expected ESP32-S2 ROM download mode 303A:0002. Hold 0 + tap RST first.",
                file=sys.stderr,
            )
            return 1
    else:
        probe_res = subprocess.run(probe_cmd, capture_output=True, text=True)
        probe_rc = probe_res.returncode
        (logs_dir / f"{stamp}_{target}.probe.log").write_text(probe_res.stdout + "\n" + probe_res.stderr, encoding="utf-8")
        if probe_rc != 0:
            print(f"PROBE_FAILED rc={probe_rc}; stopped before write.", file=sys.stderr)
            return probe_rc

    write_res = subprocess.run(write_cmd, capture_output=True, text=True)
    (logs_dir / f"{stamp}_{target}.write.log").write_text(write_res.stdout + "\n" + write_res.stderr, encoding="utf-8")
    receipt = {
        "timestamp": stamp,
        "target": target,
        "firmware_id": profile["firmware_id"],
        "chip": profile["chip"],
        "port": port,
        "probe_rc": probe_rc,
        "write_rc": write_res.returncode,
        "hash_verified_count": write_res.stdout.count("Hash of data verified."),
        "expected_image_count": len(verified_map[target]),
        "cold_boot_tested": False,
    }
    (logs_dir / f"{stamp}_{target}.receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if write_res.returncode != 0 or receipt["hash_verified_count"] != receipt["expected_image_count"]:
        print(f"FLASH_FAILED rc={write_res.returncode} hashes={receipt['hash_verified_count']}/{receipt['expected_image_count']}", file=sys.stderr)
        return 1

    print(f"FLASH_OK target={target} firmware_id={profile['firmware_id']} hashes={receipt['hash_verified_count']}/{receipt['expected_image_count']} receipt={stamp}_{target}.receipt.json")
    if profile["chip"] == "esp32s2":
        print("NEXT: ESP32-S2 used no_reset_stub; unplug USB (or press RST once) after wiring/power check to boot new firmware.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
