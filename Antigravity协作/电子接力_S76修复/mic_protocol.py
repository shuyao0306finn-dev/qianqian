import re, json
from pathlib import Path

MIN_CONFIDENCE_MILLI = 250


def parse(text):
    rows = []
    for line in text.splitlines():
        clean = re.sub(r'\x1b\[[0-9;]*m', '', line)
        match = re.search(r'\b[IDEW] \((\d+)\) [^:]+: (.*)', clean)
        if match:
            rows.append({
                'ms': int(match[1]),
                'level': clean[match.start()],
                'text': match[2],
                'fields': dict(re.findall(r'(\w+)=([^\s;]+)', match[2])),
            })
        elif re.search(
            r'panic|Brownout|Guru Meditation|Backtrace:|abort\(\)|ESP_ERROR_CHECK failed|Rebooting\.\.\.|rst:0x',
            clean,
            re.I,
        ):
            rows.append({'ms': -1, 'level': 'E', 'text': clean, 'fields': {}})
    return rows


def fatal_event(row):
    text = row['text']
    if row.get('level') == 'E' or re.search(
        r'CODEC_(READ|WRITE)_FAILED|MIC_(READ|MODEL)_FAILED|VOLUME_APPLY_FAILED|i2s_channel_disable|MIC_WINDOW_EXPIRED|Guru Meditation|panic|Brownout|Backtrace:|Rebooting\.\.\.|rst:0x',
        text,
        re.I,
    ):
        return 'Device fatal event: ' + text
    if row['fields'].get('model_failed') == '1':
        return 'Device model initialization failed: ' + text
    return None


def evaluate(rows, voice=False):
    def require(ok, message):
        if not ok:
            raise ValueError(message)

    require(not any(fatal_event(row) for row in rows), 'Device error; do not accept')
    levels = [r for r in rows if 'MIC_LEVEL' in r['text']]
    require(
        len(levels) >= 3 and any(int(r['fields'].get('peak', '0')) > 0 for r in levels),
        'Real microphone level evidence absent',
    )
    require(all(r['fields'].get('input_enabled') == '1' for r in levels), 'Microphone disabled')
    if not voice:
        return {
            'mic_samples_reported': sum(int(r['fields']['samples']) for r in levels),
            'nonzero_level': True,
            'max_peak': max(int(r['fields'].get('peak', '0')) for r in levels),
            'scope': 'digital input levels, not recognition/physical sensitivity calibration',
        }

    seen = {}
    used = set()
    vocabulary = json.loads((Path(__file__).parent / 'commands.json').read_text(encoding='utf-8'))
    applied = []
    for row in rows:
        f = row['fields']
        if 'VOICE_RECOGNIZED' in row['text']:
            require(
                f.get('source') == 'multinet' and f.get('model') == 'mn6_cn',
                'Recognition must be actual local model',
            )
            require(
                int(f.get('confidence_milli', '0')) >= MIN_CONFIDENCE_MILLI,
                f'Low confidence (<{MIN_CONFIDENCE_MILLI})',
            )
            require(
                bool(f.get('phrase_cn')) and bool(f.get('recognized_pinyin')),
                'Recognized vocabulary text absent',
            )
            phrase = int(f.get('phrase_id', '-1'))
            require(0 <= phrase < len(vocabulary), 'Unknown recognized phrase index')
            expected = vocabulary[phrase]
            require(
                int(f['command_id']) == expected['id']
                and f['phrase_cn'] == expected['chinese']
                and ('recognized_pinyin=' + expected['pinyin']) in row['text'],
                'Recognized vocabulary identity mismatch',
            )
            sequence = int(f['sequence'])
            require(sequence not in seen, 'Duplicate recognition sequence')
            seen[sequence] = f
        if 'VOLUME_APPLIED' in row['text'] and f.get('source') == 'microphone':
            sequence = int(f['sequence'])
            require(sequence in seen, 'No real recognized phrase before applied volume')
            require(sequence not in used, 'Duplicate volume application')
            used.add(sequence)
            require(f.get('mic_enabled') == '1', 'Mute disabled microphone')
            applied.append(int(f['value']))

    require(applied == [50, 60, 50, 0, 50, 100], 'Expected batch: 50, larger, smaller, mute, restore, 100')
    require(len(seen) == 6, 'Missing or extra recognition; do not claim exact command coverage')
    ids = [int(x['command_id']) for x in seen.values()]
    require(
        ids == [51, 102, 103, 1, 105, 101] or ids == [51, 102, 103, 104, 105, 101],
        'Wrong command IDs',
    )
    return {
        'recognized_commands': 6,
        'applied_volumes': applied,
        'confidences_milli': [int(x['confidence_milli']) for x in seen.values()],
        'mute_voice_restore': True,
        'scope': 'real recognition/apply log; user must separately judge actual volume/mute/unmute sound',
    }
