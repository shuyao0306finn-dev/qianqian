"""Offline positive + negative regression tests for a80_flash_tool.py (zero COM access)."""

from __future__ import annotations

import copy
import json
import pathlib
import tempfile
import sys

import a80_flash_tool as tool

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE.parent.parent
PLAN_PATH = HERE / "a80_flash_plan.json"


def main() -> int:
    # 1. Real plan: all 5 profiles pass offline verification with zero hardware access
    assert tool.main(["--plan", str(PLAN_PATH), "--workspace", str(WS), "--target", "all"]) == 0
    for t in ("a81-s3", "a80-s3", "a78-s2", "a77-s3-recover", "v31-s2-recover"):
        assert tool.main(["--plan", str(PLAN_PATH), "--workspace", str(WS), "--target", t]) == 0

    base_plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))

    # 2. Negative: --execute with --target all MUST fail (exit 2)
    assert tool.main(["--plan", str(PLAN_PATH), "--workspace", str(WS), "--target", "all", "--execute"]) == 2

    # 3. Negative: --execute without --port MUST fail (exit 2)
    assert tool.main(["--plan", str(PLAN_PATH), "--workspace", str(WS), "--target", "a80-s3", "--execute"]) == 2

    # 4. Negative: unknown target MUST fail (exit 2)
    assert tool.main(["--plan", str(PLAN_PATH), "--workspace", str(WS), "--target", "bad-target"]) == 2

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)

        # 5. Negative: missing file rejected
        p_miss = copy.deepcopy(base_plan)
        p_miss["profiles"]["a80-s3"]["images"][0]["path"] = "nonexistent/bootloader.bin"
        ok, errs, _ = tool.verify_profile("a80-s3", p_miss["profiles"]["a80-s3"], WS)
        assert not ok and any("missing file" in e for e in errs)

        # 6. Negative: corrupted SHA256 rejected
        p_sha = copy.deepcopy(base_plan)
        p_sha["profiles"]["a80-s3"]["images"][3]["sha256"] = "0" * 64
        ok, errs, _ = tool.verify_profile("a80-s3", p_sha["profiles"]["a80-s3"], WS)
        assert not ok and any("sha256 mismatch" in e for e in errs)

        # 7. Negative: wrong chip_id (S2 binary under S3 target) rejected
        p_chip = copy.deepcopy(base_plan)
        p_chip["profiles"]["a80-s3"]["chip_id"] = 2
        ok, errs, _ = tool.verify_profile("a80-s3", p_chip["profiles"]["a80-s3"], WS)
        assert not ok and any("chip_id" in e for e in errs)

        # 8. Negative: partition overflow (> max_partition_bytes) rejected
        p_ov = copy.deepcopy(base_plan)
        p_ov["profiles"]["a80-s3"]["images"][4]["max_partition_bytes"] = 1024
        ok, errs, _ = tool.verify_profile("a80-s3", p_ov["profiles"]["a80-s3"], WS)
        assert not ok and any("exceeds partition" in e for e in errs)

        # 9. Negative: overlapping flash offsets rejected
        p_lap = copy.deepcopy(base_plan)
        p_lap["profiles"]["a78-s2"]["images"][1]["offset"] = "0x2000"  # inside bootloader 0x1000..0x6740
        ok, errs, _ = tool.verify_profile("a78-s2", p_lap["profiles"]["a78-s2"], WS)
        assert not ok and any("flash overlap" in e for e in errs)

        # 10. Negative: corrupted binary header (magic != 0xE9) rejected
        bad_bin = tmp / "bad.bin"
        bad_bin.write_bytes(b"\x00" * 64)
        p_hdr = copy.deepcopy(base_plan)
        p_hdr["profiles"]["a78-s2"]["images"] = [
            {
                "name": "app",
                "offset": "0x10000",
                "path": "bad.bin",
                "size": 64,
                "sha256": tool.sha256_file(bad_bin),
                "check_esp_header": True,
            }
        ]
        ok, errs, _ = tool.verify_profile("a78-s2", p_hdr["profiles"]["a78-s2"], tmp)
        assert not ok and any("magic != 0xE9" in e for e in errs)

        # 11. Command builder sanity check (exact offsets, flattened real paths, S2 no_reset_stub safety)
        ok, errs, resolved = tool.verify_profile("a80-s3", base_plan["profiles"]["a80-s3"], WS)
        assert ok and not errs and len(resolved) == 5
        probe_cmd, write_cmd = tool.build_esptool_commands(pathlib.Path("python.exe"), base_plan["profiles"]["a80-s3"], "COM7", resolved)
        assert "--chip" in probe_cmd and "esp32s3" in probe_cmd and "chip_id" in probe_cmd
        assert "0x800000" in write_cmd and "0x20000" in write_cmd and "0x0" in write_cmd
        assert write_cmd[write_cmd.index("--after") + 1] == "hard_reset"

        ok_s2, errs_s2, res_s2 = tool.verify_profile("a78-s2", base_plan["profiles"]["a78-s2"], WS)
        assert ok_s2 and not errs_s2 and len(res_s2) == 3
        p_s2, w_s2 = tool.build_esptool_commands(pathlib.Path("python.exe"), base_plan["profiles"]["a78-s2"], "COM5", res_s2)
        assert p_s2 == []
        assert w_s2[w_s2.index("--after") + 1] == "no_reset_stub" and w_s2[w_s2.index("--baud") + 1] == "115200"

    print("A80_FLASH_TOOL_TESTS_PASS positive=6 negative=7")
    return 0


if __name__ == "__main__":
    sys.exit(main())
