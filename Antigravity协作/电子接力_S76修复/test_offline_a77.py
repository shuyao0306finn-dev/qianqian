"""Comprehensive offline regression tests for A77-LOCAL-MICVOL-1 (zero real COM port access)."""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
WS_ROOT = HERE.parent.parent
S76_DIR = WS_ROOT / '嵌入式开发/点点/S76'
TOOLS_ROOT = WS_ROOT / '嵌入式开发/点点/.tools'

import mic_protocol
import model_pack
import upload_local_audio
import audio_console


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def run_cpp_host_tests():
    """Compile and execute actual C++ unit tests against shared headers (voice_matcher.h, volume_control.h, model_preflight.h)."""
    import os
    zig = next(TOOLS_ROOT.glob('zig-host-*/zig-*/zig.exe'), None)
    if zig is None:
        return {'cpp_host_tests': 'skipped_no_host_compiler'}
    test_cpp = r'''
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <vector>
#include "voice_matcher.h"
#include "volume_control.h"
#include "model_preflight.h"

int main() {
    // 1. DcBlocker removes DC offset while preserving 400Hz speech tone
    DcBlocker dc;
    double out_sum = 0.0;
    int max_ac = 0;
    for (int i = 0; i < 4000; ++i) {
        double s = 1200.0 + 3000.0 * std::sin(2.0 * 3.1415926535 * 400.0 * i / 16000.0);
        int16_t y = dc.ProcessSample(static_cast<int16_t>(s));
        if (i >= 2000) {
            out_sum += y;
            int a = y < 0 ? -y : y;
            if (a > max_ac) max_ac = a;
        }
    }
    double residual_dc = out_sum / 2000.0;
    assert(std::fabs(residual_dc) < 25.0);
    assert(max_ac > 2700 && max_ac < 3300);

    // 2. ResolveVoicePhraseIndex handles valid phrase_id AND MN6 FST raw_phrase_id=0/-1 AND yi_liang alias
    assert(voice_command_count == 262);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 51, 100, "yin liang tiao dao wu shi") == 100);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 51, 0, "yin liang tiao dao wu shi") == 100);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 51, -1, "tiao dao wu shi") == 101);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 51, 0, "  tiao   dao   wu  shi  ") == 101);
    int yi50 = ResolveVoicePhraseIndex(voice_commands, voice_command_count, 51, 0, "yi liang tiao dao wu shi");
    assert(yi50 >= 206 && voice_commands[yi50].id == 51 && std::strcmp(voice_commands[yi50].pinyin, "yi liang tiao dao wu shi") == 0);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 51, -1, "") == 100); // fallback by id
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 102, 0, "da yi dian") == 202);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 103, -1, "xiao yi dian") == 203);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 104, 0, "jing yin") == 204);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 105, 0, "hui fu yin liang") == 205);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 101, 0, "yin liang tiao dao yi bai") == 200);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 999, 0, "yin liang") == -1);
    assert(ResolveVoicePhraseIndex(voice_commands, voice_command_count, 0, 0, "") == -1);

    // 3. VoiceShouldAccept boundary checks (250 milli = 0.25)
    const char* reason = nullptr;
    assert(VoiceShouldAccept(100, 0.25f, 250, 51, -1, 5000, 0, 1200, reason));
    assert(reason == nullptr);
    assert(VoiceShouldAccept(100, 0.2496f, 250, 51, -1, 5000, 0, 1200, reason)); // rounds to 250
    assert(!VoiceShouldAccept(100, 0.249f, 250, 51, -1, 5000, 0, 1200, reason));
    assert(std::strcmp(reason, "low_prob") == 0);
    assert(!VoiceShouldAccept(-1, 0.99f, 250, 999, -1, 5000, 0, 1200, reason));
    assert(std::strcmp(reason, "unknown_id") == 0);
    assert(!VoiceShouldAccept(100, 0.85f, 250, 51, 51, 5500, 5000, 1200, reason));
    assert(std::strcmp(reason, "debounce") == 0);
    assert(VoiceShouldAccept(100, 0.85f, 250, 51, 51, 6200, 5000, 1200, reason));

    // 4. VoiceIdleResetTracker: resets during idle silence, NEVER during active speech
    VoiceIdleResetTracker tracker;
    int resets = 0;
    for (int i = 0; i < 40; ++i) {
        if (tracker.ObserveChunk(210, 42)) ++resets;
    }
    assert(resets == 1 && !tracker.speech_active);
    // Speech onset!
    assert(!tracker.ObserveChunk(4500, 600));
    assert(tracker.speech_active);
    // Trailing silence MUST NOT trigger reset until OnModelReset()
    for (int i = 0; i < 100; ++i) {
        assert(!tracker.ObserveChunk(200, 40));
    }
    assert(tracker.speech_active);
    tracker.OnModelReset();
    assert(!tracker.speech_active);

    // 5. VoiceFormatLogToken & VoiceParseThresholdPercent
    char tok[32];
    VoiceFormatLogToken("  yin liang;tiao  dao  ", tok, sizeof(tok));
    assert(std::strcmp(tok, "yin_liang_tiao_dao") == 0);
    VoiceFormatLogToken("", tok, sizeof(tok));
    assert(std::strcmp(tok, "-") == 0);
    VoiceFormatLogToken(nullptr, tok, sizeof(tok));
    assert(std::strcmp(tok, "-") == 0);

    int pct = 0;
    assert(!VoiceParseThresholdPercent("9", pct));
    assert(VoiceParseThresholdPercent("10", pct) && pct == 10);
    assert(VoiceParseThresholdPercent("30", pct) && pct == 30);
    assert(VoiceParseThresholdPercent("95", pct) && pct == 95);
    assert(!VoiceParseThresholdPercent("96", pct));
    assert(!VoiceParseThresholdPercent("abc", pct));

    // 6. VolumeState invariants (0..100, mute preserves last_audible, restore recovers)
    VolumeState vs{100, 100};
    assert(VolumeApply(vs, VolumeKind::Set, 50) && vs.value == 50 && vs.last_audible == 50);
    assert(VolumeApply(vs, VolumeKind::Relative, 10) && vs.value == 60 && vs.last_audible == 60);
    assert(VolumeApply(vs, VolumeKind::Relative, -10) && vs.value == 50 && vs.last_audible == 50);
    assert(VolumeApply(vs, VolumeKind::Set, 0) && vs.value == 0 && vs.last_audible == 50);
    assert(VolumeApply(vs, VolumeKind::Restore, 0) && vs.value == 50 && vs.last_audible == 50);
    assert(VolumeApply(vs, VolumeKind::Set, 100) && vs.value == 100 && vs.last_audible == 100);
    assert(!VolumeApply(vs, VolumeKind::Set, -1));
    assert(!VolumeApply(vs, VolumeKind::Set, 101));

    std::printf("CPP_HOST_TESTS_PASS\n");
    return 0;
}
'''
    with tempfile.TemporaryDirectory(dir=HERE / '_tmp') as td:
        src = Path(td) / 'test_a77.cpp'
        exe = Path(td) / 'test_a77.exe'
        src.write_text(test_cpp, encoding='utf-8')
        env = os.environ.copy()
        tmp_dir = HERE / '_tmp'
        zig_cache = tmp_dir / 'zig-cache'
        zig_cache.mkdir(parents=True, exist_ok=True)
        env['TEMP'] = str(tmp_dir)
        env['TMP'] = str(tmp_dir)
        env['LOCALAPPDATA'] = str(tmp_dir)
        env['ZIG_GLOBAL_CACHE_DIR'] = str(zig_cache)
        env['ZIG_LOCAL_CACHE_DIR'] = str(zig_cache)
        cmd = [str(zig), 'c++', '-std=c++17', '-O2', '-I', str(HERE / 'source/main'), str(src), '-o', str(exe)]
        res = subprocess.run(cmd, capture_output=True, text=True, env=env)
        check(res.returncode == 0, f'Host C++ compile failed (rc={res.returncode}): {res.stdout} {res.stderr}')
        run = subprocess.run([str(exe)], capture_output=True, text=True, env=env)
        check(run.returncode == 0 and 'CPP_HOST_TESTS_PASS' in run.stdout, f'Host C++ run failed: {run.stdout} {run.stderr}')
    return {'cpp_host_tests': 'PASS', 'compiler': zig.name}


def run_protocol_and_pack_tests():
    # 1. Verify S76 original directory is 100% untouched!
    s76_id = json.loads((S76_DIR / 's3-identity.json').read_text(encoding='utf-8'))
    for rel, expected_sha in s76_id.items():
        actual = upload_local_audio.sha(WS_ROOT / '嵌入式开发/点点' / rel)
        check(actual == expected_sha, f'S76 read-only violation on {rel}!')

    # 2. Verify A77 identity & artifact plan & model pack
    imgs = upload_local_audio.plan()
    check(len(imgs) == 5, 'Expected 5 images')
    models = model_pack.unpack_asset((HERE / 'artifacts/local/generated_assets.bin').read_bytes())
    check(set(models) == {'mn6_cn', 'fst'}, 'Model pack inventory mismatch')

    # 3. Verify all 206 commands in commands.json use only syllables present in mn6_cn/vocab
    vocab_raw = models['mn6_cn']['vocab'].decode('utf-8')
    vocab = set()
    for line in vocab_raw.splitlines():
        tok = line.split('\t')[0].strip()
        if tok.startswith('▁'):
            vocab.add(tok[1:])
    cmds = json.loads((HERE / 'commands.json').read_text(encoding='utf-8'))
    check(len(cmds) == 262, f'Expected 262 commands, got {len(cmds)}')
    seen_pinyins = set()
    for c in cmds:
        py = c['pinyin']
        check(py not in seen_pinyins, f'Duplicate pinyin: {py}')
        seen_pinyins.add(py)
        check(len(py) < 63, f'Pinyin too long: {py}')
        syls = py.split()
        check(len(syls) >= 2, f'Pinyin too short: {py}')
        for s in syls:
            check(s in vocab, f'Syllable {s} missing from mn6_cn vocab in {py}')

    # 4. mic_protocol positive & negative cases
    good_log = '\n'.join([
        'I (1000) A77: MIC_LEVEL samples=16384 peak=220 mean_abs=42 dc_mean=-3 input_enabled=1 volume=100 mn_calls=32 mn_timeouts=0 mn_detected=0 speech_active=0',
        'I (2024) A77: MIC_LEVEL samples=16384 peak=7200 mean_abs=980 dc_mean=-2 input_enabled=1 volume=100 mn_calls=64 mn_timeouts=0 mn_detected=1 speech_active=1',
        'I (2100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=1 command_id=51 phrase_id=100 raw_phrase_id=0 confidence_milli=542 mn_str=yin_liang_tiao_dao_wu_shi mn_raw=yin_liang_tiao_dao_wu_shi phrase_cn=音量调到五十 recognized_pinyin=yin liang tiao dao wu shi',
        'I (2105) A77: VOLUME_APPLIED value=50 source=microphone sequence=1 mic_enabled=1',
        'I (4000) A77: MIC_LEVEL samples=16384 peak=6800 mean_abs=850 dc_mean=-1 input_enabled=1 volume=50 mn_calls=96 mn_timeouts=0 mn_detected=2 speech_active=1',
        'I (4100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=2 command_id=102 phrase_id=202 raw_phrase_id=0 confidence_milli=610 mn_str=da_yi_dian mn_raw=da_yi_dian phrase_cn=大一点 recognized_pinyin=da yi dian',
        'I (4105) A77: VOLUME_APPLIED value=60 source=microphone sequence=2 mic_enabled=1',
        'I (6100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=3 command_id=103 phrase_id=203 raw_phrase_id=0 confidence_milli=590 mn_str=xiao_yi_dian mn_raw=xiao_yi_dian phrase_cn=小一点 recognized_pinyin=xiao yi dian',
        'I (6105) A77: VOLUME_APPLIED value=50 source=microphone sequence=3 mic_enabled=1',
        'I (8100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=4 command_id=1 phrase_id=1 raw_phrase_id=0 confidence_milli=480 mn_str=tiao_dao_ling mn_raw=tiao_dao_ling phrase_cn=调到零 recognized_pinyin=tiao dao ling',
        'I (8105) A77: VOLUME_APPLIED value=0 source=microphone sequence=4 mic_enabled=1',
        'I (10100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=5 command_id=105 phrase_id=205 raw_phrase_id=0 confidence_milli=720 mn_str=hui_fu_yin_liang mn_raw=hui_fu_yin_liang phrase_cn=恢复音量 recognized_pinyin=hui fu yin liang',
        'I (10105) A77: VOLUME_APPLIED value=50 source=microphone sequence=5 mic_enabled=1',
        'I (12100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=6 command_id=101 phrase_id=200 raw_phrase_id=0 confidence_milli=250 mn_str=yin_liang_tiao_dao_yi_bai mn_raw=yin_liang_tiao_dao_yi_bai phrase_cn=音量调到一百 recognized_pinyin=yin liang tiao dao yi bai',
        'I (12105) A77: VOLUME_APPLIED value=100 source=microphone sequence=6 mic_enabled=1',
    ])
    rows = mic_protocol.parse(good_log)
    res = mic_protocol.evaluate(rows, voice=True)
    check(res['recognized_commands'] == 6 and res['applied_volumes'] == [50, 60, 50, 0, 50, 100], 'Good 6-phrase pass failed')

    # Negative: confidence 249 must fail
    bad_low = good_log.replace('confidence_milli=250', 'confidence_milli=249')
    try:
        mic_protocol.evaluate(mic_protocol.parse(bad_low), voice=True)
        raise AssertionError('Expected failure for confidence 249')
    except ValueError:
        pass

    # Negative: mic disabled during mute must fail
    bad_mic = good_log.replace('value=0 source=microphone sequence=4 mic_enabled=1', 'value=0 source=microphone sequence=4 mic_enabled=0')
    try:
        mic_protocol.evaluate(mic_protocol.parse(bad_mic), voice=True)
        raise AssertionError('Expected failure for mic_enabled=0')
    except ValueError:
        pass

    # Negative: Guru Meditation / panic must trigger fatal_event
    panic_rows = mic_protocol.parse('Guru Meditation Error: Core 0 panic\'ed (LoadProhibited).')
    check(len(panic_rows) == 1 and mic_protocol.fatal_event(panic_rows[0]) is not None, 'Panic not flagged fatal')

    # 5. Offline CLI checks (zero serial access)
    check(upload_local_audio.main(['--port', 'COM97']) == 0, 'upload offline check failed')
    check(audio_console.main(['--port', 'COM97', '--scenario', 'microphone']) == 0, 'console mic offline check failed')
    check(audio_console.main(['--port', 'COM97', '--scenario', 'voice-volume']) == 0, 'console voice offline check failed')

    # 6. write_pass strict verification
    fake_esptool_ok = '\n'.join(
        f"Wrote {img['tool_write_size']} bytes (1234 compressed) at {img['offset']} in 1.0 seconds\nHash of data verified."
        for img in imgs
    )
    check(upload_local_audio.write_pass(0, fake_esptool_ok, imgs), 'write_pass valid failed')
    check(not upload_local_audio.write_pass(0, fake_esptool_ok.replace('Hash of data verified.', '', 1), imgs), 'write_pass missing hash must fail')
    check(upload_local_audio.probe_pass(0, 'Chip is ESP32-S3 (QFN56)\nDetected flash size: 16MB\n'), 'probe_pass valid failed')
    check(not upload_local_audio.probe_pass(0, 'Chip is ESP32-S2\nDetected flash size: 4MB\n'), 'probe_pass wrong chip must fail')

    # 7. Mock-serial end-to-end audio_console test (zero real COM port!)
    class FakePort:
        device = 'COM97'
        vid = 0x1A86
        pid = 0x7523

    class FakeSerial:
        def __init__(self, *a, **kw):
            self.dtr = False
            self.rts = False
            self.port = None
            self.rx_chunks = []
            self.closed = False
            self.step = 0

        def open(self):
            pass

        def close(self):
            self.closed = True

        def write(self, data):
            cmd = data.decode().strip()
            if cmd == 'STATUS':
                self.rx_chunks.append(b'I (100) A77: A77-LOCAL-MICVOL-2 volume=100 mic_ready=1 model_ready=0 model_loading=0 listening=0 model_failed=0 idle=1 det_threshold_milli=250\n')
            elif cmd == 'MODEL_INIT':
                self.rx_chunks.append(b'I (200) A77: MODEL_READY model=mn6_cn sample_rate=16000 channels=1 chunk=512 phrases=262 det_threshold_milli=250 local_only=1\n')
            elif cmd == 'MIC_START':
                self.rx_chunks.append(b'I (300) A77: MIC_LISTENING active=1 max_seconds=180 recognition=1 det_threshold_milli=300\n')
                self.rx_chunks.append(b'I (1300) A77: MIC_LEVEL samples=16384 peak=220 mean_abs=42 dc_mean=-3 input_enabled=1 volume=100 mn_calls=32 mn_timeouts=0 mn_detected=0 speech_active=0\n')
                self.rx_chunks.append(b'I (2300) A77: MIC_LEVEL samples=16384 peak=7200 mean_abs=980 dc_mean=-2 input_enabled=1 volume=100 mn_calls=64 mn_timeouts=0 mn_detected=1 speech_active=1\n')
                self.rx_chunks.append(b'I (2310) A77: MIC_LEVEL samples=16384 peak=6800 mean_abs=850 dc_mean=-1 input_enabled=1 volume=100 mn_calls=96 mn_timeouts=0 mn_detected=1 speech_active=1\n')
                self.rx_chunks.append('I (2400) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=1 command_id=51 phrase_id=100 raw_phrase_id=0 confidence_milli=542 mn_str=yin_liang_tiao_dao_wu_shi mn_raw=yin_liang_tiao_dao_wu_shi phrase_cn=音量调到五十 recognized_pinyin=yin liang tiao dao wu shi\n'.encode())
                self.rx_chunks.append(b'I (2405) A77: VOLUME_APPLIED value=50 source=microphone sequence=1 mic_enabled=1\n')
            elif cmd == 'TONE':
                self.step += 1
                self.rx_chunks.append(f'I ({3000 + self.step * 1000}) AudioService: S72 SFX_END id=1 epoch=1 at_us=1000\n'.encode())
                next_events = {
                    1: ('I (4100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=2 command_id=102 phrase_id=202 raw_phrase_id=0 confidence_milli=610 mn_str=da_yi_dian mn_raw=da_yi_dian phrase_cn=大一点 recognized_pinyin=da yi dian\n',
                        'I (4105) A77: VOLUME_APPLIED value=60 source=microphone sequence=2 mic_enabled=1\n'),
                    2: ('I (5100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=3 command_id=103 phrase_id=203 raw_phrase_id=0 confidence_milli=590 mn_str=xiao_yi_dian mn_raw=xiao_yi_dian phrase_cn=小一点 recognized_pinyin=xiao yi dian\n',
                        'I (5105) A77: VOLUME_APPLIED value=50 source=microphone sequence=3 mic_enabled=1\n'),
                    3: ('I (6100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=4 command_id=1 phrase_id=1 raw_phrase_id=0 confidence_milli=480 mn_str=tiao_dao_ling mn_raw=tiao_dao_ling phrase_cn=调到零 recognized_pinyin=tiao dao ling\n',
                        'I (6105) A77: VOLUME_APPLIED value=0 source=microphone sequence=4 mic_enabled=1\n'),
                    4: ('I (7100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=5 command_id=105 phrase_id=205 raw_phrase_id=0 confidence_milli=720 mn_str=hui_fu_yin_liang mn_raw=hui_fu_yin_liang phrase_cn=恢复音量 recognized_pinyin=hui fu yin liang\n',
                        'I (7105) A77: VOLUME_APPLIED value=50 source=microphone sequence=5 mic_enabled=1\n'),
                    5: ('I (8100) A77: VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=6 command_id=101 phrase_id=200 raw_phrase_id=0 confidence_milli=410 mn_str=yin_liang_tiao_dao_yi_bai mn_raw=yin_liang_tiao_dao_yi_bai phrase_cn=音量调到一百 recognized_pinyin=yin liang tiao dao yi bai\n',
                        'I (8105) A77: VOLUME_APPLIED value=100 source=microphone sequence=6 mic_enabled=1\n'),
                }
                if self.step in next_events:
                    for ev in next_events[self.step]:
                        self.rx_chunks.append(ev.encode())
            elif cmd == 'MIC_STOP':
                self.rx_chunks.append(b'I (9900) A77: MIC_LISTENING active=0\n')
            return len(data)

        def read(self, n):
            if self.rx_chunks:
                return self.rx_chunks.pop(0)
            import time
            time.sleep(0.01)
            return b''

    fake_serial_mod = mock.MagicMock()
    fake_serial_mod.Serial = FakeSerial
    fake_list_ports = mock.MagicMock()
    fake_list_ports.comports.return_value = [FakePort()]
    fake_tools = mock.MagicMock()
    fake_tools.list_ports = fake_list_ports
    fake_serial_mod.tools = fake_tools

    with mock.patch.dict(sys.modules, {'serial': fake_serial_mod, 'serial.tools': fake_tools, 'serial.tools.list_ports': fake_list_ports}):
        with mock.patch('builtins.input', return_value='COM97'), mock.patch('time.sleep', return_value=None):
            rc = audio_console.main(['--port', 'COM97', '--scenario', 'voice-volume', '--execute', '--approved'])
            check(rc == 0, f'Mock voice-volume scenario failed with rc={rc}')

    return {'s76_readonly_verified': True, 'vocab_206_verified': True, 'protocol_and_mock_serial': 'PASS'}


def main():
    report = {}
    report.update(run_cpp_host_tests())
    report.update(run_protocol_and_pack_tests())
    (HERE / 'logs/offline-tests.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print('ALL_A77_OFFLINE_TESTS_PASS')


if __name__ == '__main__':
    main()
