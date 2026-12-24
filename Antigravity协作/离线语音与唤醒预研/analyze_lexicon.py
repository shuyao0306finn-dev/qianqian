"""Generate and audit Qianqian offline wake-word & shortcut command lexicon against installed ESP-SR mn6_cn/mn7_cn vocab.

Strictly offline research tool inside Antigravity协作/离线语音与唤醒预研/.
Never touches A77-LOCAL-MICVOL-2, Codex directories, network, or hardware COM ports.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS_ROOT = HERE.parent.parent
MN6_VOCAB = WS_ROOT / '嵌入式开发/点点/S76/source/managed_components/espressif__esp-sr/model/multinet_model/mn6_cn/vocab'
MN7_VOCAB = WS_ROOT / '嵌入式开发/点点/S76/source/managed_components/espressif__esp-sr/model/multinet_model/mn7_cn/vocab'
S76_COMMANDS = WS_ROOT / '嵌入式开发/点点/S76/commands.json'

# Known Mandarin / Southwest Mandarin ASR phonetic confusion groups for MultiNet toneless pinyin
CONFUSION_MAP = {
    'yin': {'yi', 'ying'},
    'yi': {'yin'},
    'ying': {'yin', 'yi'},
    'lin': {'ling', 'ning'},
    'ling': {'lin', 'ning'},
    'jing': {'jin'},
    'jin': {'jing', 'ji'},
    'qian': {'qiang', 'tian', 'jian'},
    'qiang': {'qian'},
    'ni': {'li'},
    'li': {'ni'},
    'si': {'shi'},
    'shi': {'si'},
    'san': {'shan'},
    'shan': {'san'},
    'zui': {'zhui'},
    'zhui': {'zui'},
    'zhuan': {'zuan'},
    'zhu': {'zu'},
}


def load_vocab(path: Path) -> set[str]:
    vocab = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        tok = line.split('\t')[0].strip()
        if tok.startswith('▁'):
            vocab.add(tok[1:])
    return vocab


def build_lexicon() -> list[dict]:
    base_s76 = json.loads(S76_COMMANDS.read_text(encoding='utf-8'))
    assert len(base_s76) == 206

    by_val = {}
    for item in base_s76:
        if 1 <= item['id'] <= 101 and item['pinyin'].startswith('tiao dao '):
            val = item['id'] - 1
            num_py = item['pinyin'][len('tiao dao '):]
            by_val[val] = (item['id'], '音量' + item['chinese'], num_py)
    assert len(by_val) == 101

    entries: list[dict] = []
    seen_py: set[str] = set()

    def add(
        cmd_id: int,
        tier: str,
        intent: str,
        chinese: str,
        pinyin: str,
        alias_kind: str = 'canonical',
        suppress_speech: bool = False,
        standby_eligible: bool = False,
        note: str = '',
    ):
        py = ' '.join(pinyin.strip().split())
        if py in seen_py:
            raise ValueError(f'Duplicate pinyin in lexicon design: {py}')
        seen_py.add(py)
        syls = py.split()
        entries.append({
            'phrase_index': len(entries),
            'command_id': cmd_id,
            'tier': tier,
            'intent': intent,
            'chinese': chinese,
            'pinyin': py,
            'syllable_count': len(syls),
            'alias_kind': alias_kind,
            'suppress_speech': suppress_speech,
            'standby_eligible': standby_eligible,
            'note': note,
        })

    # =========================================================================
    # 1. Exact 0..100 integer volume commands (command_id 1..101 -> value 0..100)
    # =========================================================================
    for item in base_s76:
        cid = item['id']
        if 1 <= cid <= 101:
            add(cid, 'volume_exact_0_100', f'volume_set:{cid - 1}', item['chinese'], item['pinyin'], 'canonical')

    # Acoustic aliases for 5-step anchor volumes (0, 5, 10, ..., 100) based on real-board S3 evidence (yi_liang)
    for val in range(0, 101, 5):
        cid, cn, num_py = by_val[val]
        add(cid, 'volume_alias', f'volume_set:{val}', cn, f'yi liang tiao dao {num_py}', 'acoustic_alias',
            note='实板证据：yin 脱鼻音 -> yi')
        add(cid, 'volume_alias', f'volume_set:{val}', cn, f'ying liang tiao dao {num_py}', 'acoustic_alias',
            note='前后鼻音容错：yin -> ying')

    # Zero / relative / mute / restore (command_id 1, 102..105)
    add(1, 'volume_alias', 'volume_set:0', '调到零', 'tiao dao lin', 'acoustic_alias', note='ling -> lin')
    add(1, 'volume_alias', 'volume_set:0', '音量调到零', 'yin liang tiao dao lin', 'acoustic_alias', note='ling -> lin')
    add(1, 'volume_alias', 'volume_set:0', '音量调到零', 'yi liang tiao dao lin', 'acoustic_alias', note='yin->yi & ling->lin')

    add(102, 'volume_control', 'volume_relative:+10', '大一点', 'da yi dian', 'canonical')
    add(102, 'volume_control', 'volume_relative:+10', '声音大一点', 'sheng yin da yi dian', 'acoustic_alias')
    add(103, 'volume_control', 'volume_relative:-10', '小一点', 'xiao yi dian', 'canonical')
    add(103, 'volume_control', 'volume_relative:-10', '声音小一点', 'sheng yin xiao yi dian', 'acoustic_alias')

    add(104, 'volume_control', 'volume_mute', '静音', 'jing yin', 'canonical', note='仅关DAC，保持拾音')
    add(104, 'volume_control', 'volume_mute', '静音', 'jin yin', 'acoustic_alias', note='jing -> jin')
    add(104, 'volume_control', 'volume_mute', '静音', 'jing yi', 'acoustic_alias', note='yin -> yi')

    add(105, 'volume_control', 'volume_restore', '恢复音量', 'hui fu yin liang', 'canonical')
    add(105, 'volume_control', 'volume_restore', '恢复音量', 'hui fu yi liang', 'acoustic_alias', note='yin -> yi')
    add(105, 'volume_control', 'volume_restore', '恢复音量', 'hui fu ying liang', 'acoustic_alias', note='yin -> ying')
    add(105, 'volume_control', 'volume_restore', '恢复声音', 'hui fu sheng yin', 'acoustic_alias')

    # =========================================================================
    # 2. Tier A Standby Wake Words (command_id 201..203) — 3 to 5 syllables ONLY
    #    Deliberately EXCLUDES bare 2-syllable "qian qian" due to high false-wake risk!
    # =========================================================================
    add(201, 'standby_wake', 'wake:qianqian', '你好钳钳', 'ni hao qian qian', 'canonical',
        standby_eligible=True, note='首推4音节主唤醒词（对齐乐鑫WakeNet9四音节黄金结构）')
    add(201, 'standby_wake', 'wake:qianqian', '你好钳钳', 'li hao qian qian', 'acoustic_alias',
        standby_eligible=True, note='n/l 容错：ni -> li')
    add(201, 'standby_wake', 'wake:qianqian', '你好钳钳', 'ni hao qiang qiang', 'acoustic_alias',
        standby_eligible=True, note='4音节前后鼻音容错：qian -> qiang（仅四音节允许，不单独开放xiao qiang）')
    add(202, 'standby_wake', 'wake:qianqian', '小钳钳', 'xiao qian qian', 'canonical',
        standby_eligible=True, note='亲昵3音节备选唤醒词（需实测误唤醒率，不加xiao qiang防撞“小强”）')
    add(203, 'standby_wake', 'wake:qianqian', '嗨钳钳', 'hai qian qian', 'canonical',
        standby_eligible=True, note='短促3音节备选唤醒词，清脆起音')
    add(204, 'standby_wake', 'wake:qianqian', '小螃蟹钳钳', 'xiao pang xie qian qian', 'canonical',
        standby_eligible=True, note='5音节低误触发全称唤醒词')

    # =========================================================================
    # 3. Tier A/B P0 Stop & Cancel (command_id 210..211) — L05 aligned, suppress_speech=True
    # =========================================================================
    add(210, 'p0_stop_cancel', 'p0:stop', '钳钳停下', 'qian qian ting xia', 'canonical',
        suppress_speech=True, standby_eligible=True, note='带昵称4音节急停，低误触发，静默优先')
    add(210, 'p0_stop_cancel', 'p0:stop', '停下来', 'ting xia lai', 'canonical',
        suppress_speech=True, standby_eligible=True, note='L05对齐3音节停机词，静默优先')
    add(210, 'p0_stop_cancel', 'p0:stop', '先停一下', 'xian ting yi xia', 'canonical',
        suppress_speech=True, standby_eligible=True, note='L05对齐4音节停机词，静默优先')
    add(210, 'p0_stop_cancel', 'p0:stop', '钳钳闭嘴', 'qian qian bi zui', 'canonical',
        suppress_speech=True, standby_eligible=True, note='播报中静默打断，不追加口头确认')
    add(210, 'p0_stop_cancel', 'p0:stop', '别说了', 'bie shuo le', 'canonical',
        suppress_speech=True, standby_eligible=False, note='播报中打断词（仅播报/激活态启用）')
    add(211, 'p0_stop_cancel', 'p0:cancel', '算了取消', 'suan le qu xiao', 'canonical',
        suppress_speech=True, standby_eligible=False, note='L05对齐取消词，静默优先')
    add(211, 'p0_stop_cancel', 'p0:cancel', '取消操作', 'qu xiao cao zuo', 'canonical',
        suppress_speech=True, standby_eligible=False, note='4音节明确取消，避免2音节“取消”误触')

    # =========================================================================
    # 4. Tier B Mode Switching (command_id 220..222) — L05 three modes
    # =========================================================================
    add(220, 'mode_switch', 'mode:focus_dnd', '我要忙了', 'wo yao mang le', 'canonical',
        suppress_speech=True, note='进入勿扰模式，遵守协作68/69：默认不播SFX_SURE')
    add(220, 'mode_switch', 'mode:focus_dnd', '专注一下', 'zhuan zhu yi xia', 'canonical',
        suppress_speech=True, note='进入勿扰模式')
    add(220, 'mode_switch', 'mode:focus_dnd', '进入勿扰', 'jin ru wu rao', 'canonical',
        suppress_speech=True, note='4音节替代裸2音节“勿扰”降误触')
    add(220, 'mode_switch', 'mode:focus_dnd', '开始干活', 'kai shi gan huo', 'canonical',
        suppress_speech=True, note='L05对齐进入勿扰')

    add(221, 'mode_switch', 'mode:companion', '忙完了', 'mang wan le', 'canonical', note='恢复伴工模式')
    add(221, 'mode_switch', 'mode:companion', '结束专注', 'jie shu zhuan zhu', 'canonical', note='恢复伴工模式')
    add(221, 'mode_switch', 'mode:companion', '出来玩', 'chu lai wan', 'canonical', note='L05对齐恢复伴工')
    add(221, 'mode_switch', 'mode:companion', '退出勿扰', 'tui chu wu rao', 'canonical', note='退出勿扰模式')

    add(222, 'mode_switch', 'mode:care_chat', '陪我聊聊', 'pei wo liao liao', 'canonical', note='进入求贴贴陪聊模式')
    add(222, 'mode_switch', 'mode:care_chat', '夸夸我', 'kua kua wo', 'canonical', note='L05对齐求贴贴模式')
    add(222, 'mode_switch', 'mode:care_chat', '有点累', 'you dian lei', 'canonical', note='L05对齐求贴贴模式（禁催睡）')
    add(222, 'mode_switch', 'mode:care_chat', '卡住了', 'ka zhu le', 'canonical', note='L05对齐排错/陪聊模式')

    return entries


def phonetic_close(syl_a: str, syl_b: str) -> bool:
    if syl_a == syl_b:
        return True
    return syl_b in CONFUSION_MAP.get(syl_a, ())


def audit_lexicon(entries: list[dict], vocab_mn6: set[str], vocab_mn7: set[str]) -> dict:
    # 1. Hard constraints
    total = len(entries)
    assert total <= 300, f'Exceeds ESP-SR README 300-phrase ceiling: {total}'
    assert vocab_mn6 == vocab_mn7, 'mn6_cn and mn7_cn vocab unexpectedly differ'

    missing_vocab = []
    too_long = []
    too_short = []
    two_syl_entries = []

    for e in entries:
        py = e['pinyin']
        syls = py.split()
        if len(py) >= 63:
            too_long.append(py)
        if len(syls) < 2:
            too_short.append(py)
        if len(syls) == 2:
            two_syl_entries.append({'chinese': e['chinese'], 'pinyin': py, 'tier': e['tier'], 'standby': e['standby_eligible']})
        for s in syls:
            if s not in vocab_mn6:
                missing_vocab.append({'pinyin': py, 'syllable': s})

    assert not missing_vocab, f'Missing syllables: {missing_vocab}'
    assert not too_long, f'Phrases >=63 chars: {too_long}'
    assert not too_short, f'Phrases <2 syllables: {too_short}'

    # 2. Prefix / suffix / substring relationships
    prefix_same_intent = []
    prefix_cross_intent = []
    substring_non_volume_conflicts = []

    for a in entries:
        sa = a['pinyin'].split()
        for b in entries:
            if a['phrase_index'] == b['phrase_index']:
                continue
            sb = b['pinyin'].split()
            if len(sa) < len(sb) and sb[:len(sa)] == sa:
                rec = {
                    'short': f"{a['chinese']} ({a['pinyin']}, {a['intent']})",
                    'long': f"{b['chinese']} ({b['pinyin']}, {b['intent']})",
                }
                if a['intent'] == b['intent']:
                    prefix_same_intent.append(rec)
                else:
                    prefix_cross_intent.append(rec)
            # Check if any non-volume phrase is a contiguous substring of another intent's phrase
            if a['tier'] not in ('volume_exact_0_100', 'volume_alias') and len(sa) < len(sb):
                for i in range(len(sb) - len(sa) + 1):
                    if sb[i:i + len(sa)] == sa and a['intent'] != b['intent']:
                        substring_non_volume_conflicts.append({
                            'short': f"{a['chinese']} ({a['pinyin']}, {a['intent']})",
                            'long': f"{b['chinese']} ({b['pinyin']}, {b['intent']})",
                        })
                        break

    # 3. Cross-intent phonetic confusion pairs (same syllable length, >=1 mismatch, all syllables phonetically close)
    phonetic_cross_intent = []
    for i, a in enumerate(entries):
        sa = a['pinyin'].split()
        for b in entries[i + 1:]:
            if a['intent'] == b['intent']:
                continue
            sb = b['pinyin'].split()
            if len(sa) != len(sb):
                continue
            diffs = [(x, y) for x, y in zip(sa, sb) if x != y]
            if len(diffs) == 1 and phonetic_close(diffs[0][0], diffs[0][1]):
                phonetic_cross_intent.append({
                    'a': f"{a['chinese']} ({a['pinyin']}, {a['intent']})",
                    'b': f"{b['chinese']} ({b['pinyin']}, {b['intent']})",
                    'diff': diffs[0],
                    'involves_non_volume': (
                        a['tier'] not in ('volume_exact_0_100', 'volume_alias')
                        or b['tier'] not in ('volume_exact_0_100', 'volume_alias')
                    ),
                })

    # 4. Standby tier safety check: ZERO 2-syllable phrases allowed in standby_eligible!
    standby_entries = [e for e in entries if e['standby_eligible']]
    standby_short = [e for e in standby_entries if e['syllable_count'] < 3]
    assert not standby_short, f'Standby tier contains <3 syllable phrase: {standby_short}'

    # 5. Summary stats
    tier_counts = dict(Counter(e['tier'] for e in entries))
    non_vol_prefix_cross = [
        x for x in prefix_cross_intent
        if 'volume_set:' not in x['short'] or 'volume_set:' not in x['long']
    ]
    non_vol_phonetic_cross = [x for x in phonetic_cross_intent if x['involves_non_volume']]

    return {
        'schema_version': '1.0',
        'verified_against_vocab': {
            'mn6_cn_entries': len(vocab_mn6),
            'mn7_cn_entries': len(vocab_mn7),
            'vocab_identical': True,
            'missing_syllables': 0,
        },
        'budget': {
            'total_phrases': total,
            'esp_sr_readme_limit': 300,
            'esp_sr_header_limit': 400,
            'headroom_under_300': 300 - total,
            'tier_counts': tier_counts,
            'standby_tier_count': len(standby_entries),
            'standby_min_syllables': min(e['syllable_count'] for e in standby_entries),
        },
        'checks': {
            'all_unique_pinyins': True,
            'all_len_under_63': True,
            'all_syllables_ge_2': True,
            'standby_no_2_syllable_phrases': True,
            'non_volume_prefix_conflicts': len(non_vol_prefix_cross),
            'non_volume_substring_conflicts': len(substring_non_volume_conflicts),
            'non_volume_phonetic_cross_intent_conflicts': len(non_vol_phonetic_cross),
            'volume_numeric_prefix_pairs_expected': len(prefix_cross_intent) - len(non_vol_prefix_cross),
            'volume_numeric_phonetic_pairs_expected': len(phonetic_cross_intent) - len(non_vol_phonetic_cross),
        },
        'two_syllable_entries_active_mode_only': two_syl_entries,
        'non_volume_prefix_conflicts_detail': non_vol_prefix_cross,
        'non_volume_substring_conflicts_detail': substring_non_volume_conflicts,
        'non_volume_phonetic_cross_intent_detail': non_vol_phonetic_cross,
        'volume_numeric_phonetic_pairs_sample': [
            x for x in phonetic_cross_intent if not x['involves_non_volume']
        ][:12],
    }


def main():
    vocab_mn6 = load_vocab(MN6_VOCAB)
    vocab_mn7 = load_vocab(MN7_VOCAB)
    entries = build_lexicon()
    report = audit_lexicon(entries, vocab_mn6, vocab_mn7)

    lexicon_doc = {
        'schema_version': '1.0',
        'date': '2026-12-07',
        'robot_nickname': '钳钳',
        'target_engines': ['mn6_cn', 'mn7_cn'],
        'hardware_tested': False,
        'notes': '离线预研词表与双层架构提案；未修改 A77-LOCAL-MICVOL-2 或任何 Codex 目录。',
        'phrases': entries,
    }
    (HERE / 'qianqian_offline_commands_v1.0.json').write_text(
        json.dumps(lexicon_doc, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    (HERE / 'lexicon_audit_report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    print(json.dumps(report['budget'], ensure_ascii=False, indent=2))
    print(json.dumps(report['checks'], ensure_ascii=False, indent=2))
    print('LEXICON_AUDIT_PASS')


if __name__ == '__main__':
    main()
