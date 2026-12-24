"""Generate synchronized voice_commands.h and commands.json (<= 300 phrases, all 0..100 + acoustic aliases)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S76_COMMANDS = HERE.parent.parent / '嵌入式开发/点点/S76/commands.json'
S76_VOCAB = HERE.parent.parent / '嵌入式开发/点点/S76/model-input/mn6_cn/vocab'


def main():
    base = json.loads(S76_COMMANDS.read_text(encoding='utf-8'))
    assert len(base) == 206

    # Build lookup from value 0..100 -> (id, chinese, number_pinyin)
    by_val = {}
    for item in base:
        if 1 <= item['id'] <= 101 and item['pinyin'].startswith('tiao dao '):
            val = item['id'] - 1
            num_py = item['pinyin'][len('tiao dao '):]
            by_val[val] = (item['id'], '音量' + item['chinese'], num_py)
    assert len(by_val) == 101

    entries = list(base)
    seen = {e['pinyin'] for e in entries}

    def add(cid, cn, py):
        if py in seen:
            return
        seen.add(py)
        entries.append({'id': cid, 'chinese': cn, 'pinyin': py})

    # Add yi_liang & ying_liang acoustic variants for all multiples of 5 (0, 5, 10, ..., 100)
    # Directly fixes real-board MN6 decode: "yi liang tiao dao wu shi" for "音量调到五十".
    for val in range(0, 101, 5):
        cid, cn, num_py = by_val[val]
        add(cid, cn, 'yi liang tiao dao ' + num_py)
        add(cid, cn, 'ying liang tiao dao ' + num_py)

    # Acoustic variants for zero / mute / restore / relative commands (in/ing, n/ng, dropped -n)
    add(1, '调到零', 'tiao dao lin')
    add(1, '音量调到零', 'yin liang tiao dao lin')
    add(1, '音量调到零', 'yi liang tiao dao lin')
    add(1, '音量调到零', 'ying liang tiao dao lin')

    add(102, '大一点', 'da dian')
    add(102, '大一点', 'sheng yin da yi dian')
    add(103, '小一点', 'xiao dian')
    add(103, '小一点', 'sheng yin xiao yi dian')

    add(104, '静音', 'jin yin')
    add(104, '静音', 'jing yi')
    add(104, '静音', 'jin yi')

    add(105, '恢复音量', 'hui fu yi liang')
    add(105, '恢复音量', 'hui fu ying liang')
    add(105, '恢复音量', 'hui fu sheng yin')

    assert len(entries) <= 300, f'Too many entries: {len(entries)}'

    # Verify every syllable exists in mn6_cn/vocab
    vocab = set()
    for line in S76_VOCAB.read_text(encoding='utf-8').splitlines():
        tok = line.split('\t')[0].strip()
        if tok.startswith('▁'):
            vocab.add(tok[1:])
    for e in entries:
        py = e['pinyin']
        assert len(py) < 63, f'Too long: {py}'
        syls = py.split()
        assert len(syls) >= 2, f'Too short: {py}'
        for s in syls:
            assert s in vocab, f'Syllable {s!r} not in mn6_cn vocab ({py})'

    # Write commands.json
    (HERE / 'commands.json').write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding='utf-8')

    # Write source/main/voice_commands.h
    lines = [
        '#pragma once',
        '#include <stddef.h>',
        'struct VoiceCommand {int id;const char* chinese;const char* pinyin;};',
        'static const VoiceCommand voice_commands[]={',
    ]
    for e in entries:
        lines.append(f'{{{e["id"]},"{e["chinese"]}","{e["pinyin"]}"}},')
    lines.append('};')
    lines.append('static const size_t voice_command_count=sizeof(voice_commands)/sizeof(voice_commands[0]);')
    (HERE / 'source/main/voice_commands.h').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Generated {len(entries)} verified phrases (<=300) into voice_commands.h and commands.json')


if __name__ == '__main__':
    main()
