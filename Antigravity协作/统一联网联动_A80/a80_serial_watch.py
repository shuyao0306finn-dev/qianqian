"""Read-only UART0 serial viewer for A80-UNIFIED-LINK-1 cold boot, Wi-Fi config, and activation code."""

from __future__ import annotations

import argparse
import datetime
import pathlib
import sys
import time

import serial  # type: ignore

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only UART0 monitor for A80 S3")
    parser.add_argument("--port", required=True, help="COM port, e.g. COM7")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--seconds", type=int, default=45, help="Watch duration in seconds (0 = until Ctrl+C)")
    args = parser.parse_args()

    port = args.port.strip().upper()
    logs_dir = HERE / "console-logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = logs_dir / f"{stamp}_a80_watch.log"

    ser = serial.Serial()
    ser.port = port
    ser.baudrate = args.baud
    ser.timeout = 0.2
    ser.dtr = False
    ser.rts = False
    ser.open()

    print(f"=== A80 串口观察已连接 ({port}, {args.baud}) ===")
    print("按板子上的 RST 键一次（或插电冷启动），这里会显示联网状态、热点名、6位验证码和唤醒日志。")
    print(f"日志自动保存到: {log_path}")
    print("（按 Ctrl+C 可随时停止）\n")

    start = time.monotonic()
    buf = b""
    try:
        with log_path.open("w", encoding="utf-8", errors="replace") as f:
            while True:
                if args.seconds > 0 and (time.monotonic() - start) >= args.seconds:
                    print("\n=== 已到设定观察时间，正常结束（板子继续运行） ===")
                    break
                chunk = ser.read(512)
                if chunk:
                    buf += chunk
                    while b"\n" in buf:
                        line_b, buf = buf.split(b"\n", 1)
                        line = line_b.decode("utf-8", errors="replace").rstrip("\r")
                        # Basic guardrail: never echo/store lines containing literal password key
                        low = line.lower()
                        if "password" in low or "passwd" in low or "psk" in low:
                            line = "[REDACTED_CREDENTIAL_LINE]"
                        print(line, flush=True)
                        f.write(line + "\n")
                        f.flush()
    except KeyboardInterrupt:
        print("\n=== 已手动停止观察（板子继续运行） ===")
    finally:
        ser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
