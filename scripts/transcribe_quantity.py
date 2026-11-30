"""Build private text overlays without rewriting shipped bank bytes or question IDs.

Usage: python scripts/transcribe_quantity.py BANK_RESOURCE_DIR MANUAL_TRANSCRIPTIONS.json
Manual entries are reviewed against original question images, including formulae and diagrams.
Output stays with the private banks; this script does not supply private exam content.
"""
import argparse
import json
import re
from pathlib import Path


def text_question(question, manual):
    """先采用人工核对的公式/图形转录，其余按明确的 A. 至 D. 标签提取。"""
    if question['id'] in manual:
        result = manual[question['id']]
    else:
        text = question.get('sourceText', '')
        markers = list(re.finditer(r'(?<!\S)([A-D])\.', text))
        assert [m[1] for m in markers] == list('ABCD'), question['id']
        result = {'stem': text[:markers[0].start()].replace('\n', '').strip(),
                  'options': [{'text': text[m.end():markers[i + 1].start() if i < 3 else len(text)]
                               .replace('\n', '').strip()} for i, m in enumerate(markers)]}
    assert result['stem'].strip() and len(result['options']) == 4, question['id']
    assert all(o['text'].strip() for o in result['options']), question['id']
    assert not question.get('materialImages'), question['id']
    assert not any(word in result['stem'] for word in ['见原题图', '如图', '图中', '表格如下:']), question['id']
    return result


def build(directory, manual):
    """整卷与专项同步转录，按来源关联重复题，保留全部原始身份及答案。"""
    papers = directory / 'practice/papers'
    entries = json.loads((papers / 'index.json').read_text())
    banks = {e['id']: json.loads((papers / (e['id'] + '.json')).read_text()) for e in entries}
    sources, overlays = {}, {}
    for e in entries:
        if e.get('section'):
            continue
        bank = banks[e['id']]
        for number, q in enumerate(bank['questions'], 1):
            legacy = e['id'].startswith(('f56c9fa049', 'f73ecd4463')) and 31 <= number <= 45
            if q.get('section') != '数量关系' and not legacy:
                continue
            if not q.get('images'):
                continue
            text = text_question(q, manual)
            overlays.setdefault(e['id'], {})[q['id']] = text
            sources[f"{bank['title']} 第{number}题"] = text
    for e in entries:
        if e.get('section') != '数量关系':
            continue
        for q in banks[e['id']]['questions']:
            if not q.get('images'):
                continue
            text = sources[q['sourcePapers'][0]]
            prefix = q['stem'].split('\n', 1)[0]
            assert prefix.startswith('【') and prefix.endswith('】'), q['id']
            overlays.setdefault(e['id'], {})[q['id']] = {**text, 'stem': prefix + '\n' + text['stem']}
    output = directory / 'practice/text'
    output.mkdir(exist_ok=True)
    for bank_id, patch in overlays.items():
        (output / (bank_id + '.json')).write_text(json.dumps(patch, ensure_ascii=False, indent=2) + '\n')
    return {bank: len(patch) for bank, patch in overlays.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('manual', type=Path)
    args = parser.parse_args()
    counts = build(args.directory, json.loads(args.manual.read_text()))
    print(json.dumps({'banks': len(counts), 'questions': sum(counts.values()), 'counts': counts}, indent=2))
