import pathlib, sys, json

physical_src = pathlib.Path(__file__).resolve().parent / 'source'
alias_src = sys.argv[1].replace('\\', '/')
build = pathlib.Path(sys.argv[2])
path = build / 'build.ninja'
s = path.read_text(encoding='utf-8')
counts = {}
for src, dst in [
    (physical_src.as_posix(), alias_src),
    (physical_src.as_posix().replace(':', '$:'), alias_src.replace(':', '$:')),
    (str(physical_src), alias_src),
]:
    counts[src] = s.count(src)
    s = s.replace(src, dst)
path.write_text(s, encoding='utf-8')
report = {'generated_file': str(path), 'replacements': counts, 'source_code_modified': False}
(pathlib.Path(__file__).parent / 'logs/path-normalization.json').write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8'
)
print('Generated Ninja path normalization:', sum(counts.values()))
