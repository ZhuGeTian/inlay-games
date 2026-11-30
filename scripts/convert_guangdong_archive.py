#!/usr/bin/env python3
"""Convert supplied 2017–2026 Guangdong PDFs, retaining original diagrams and source pages.

Requires pdfplumber/Pillow. Output and audit files contain user materials and must stay
in private/. Existing released banks are reused byte-for-byte. No answers are invented.
"""
import argparse
import base64
import copy
import hashlib
import io
import json
import logging
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pdfplumber
from PIL import Image

logging.getLogger('pdfminer').setLevel(logging.ERROR)
TOP, BOTTOM = 82, 788
SECTIONS = ['政治理论', '常识', '言语理解', '数量关系', '判断推理', '科学推理', '资料分析']
ALIASES = {'言语理解与表达': '言语理解', '常识判断': '常识', '常识应用': '常识'}
LEGACY = {'f56c9fa049b76d20ae4dd8b5873d0c0790bdc6eb9cb011f2487eab2bdfa9db81',
          'f73ecd4463b55f3573434a105fb68a24f6a16b1db1fe96a7b7841c45c27762bd'}
# 同题PDF再次导出仅元数据/换行不同；经旧转换器逐题文字、选项、图片比较确认。
LEGACY_SOURCES = {'507a14e7a512d3edcac31210c6797c3b62a706b3fd20d2325a4e4d90f6d7211e':
                  'f56c9fa049b76d20ae4dd8b5873d0c0790bdc6eb9cb011f2487eab2bdfa9db81',
                  'ccb7fee513f25a0c05f95fee48deb93066cbfcbc88c7c013e75b945a7fcc6ffb':
                  'f73ecd4463b55f3573434a105fb68a24f6a16b1db1fe96a7b7841c45c27762bd'}
VERBAL = '99b6563e7c47e88fd60063761bb565e4a12284fd80e6c25e2e3cea54d74d1d2f'
PIXELS = 16_000_000
BYTES = 16 * 1024 * 1024


def normalize(text):
    """统一PDF部首字形和全角标点，便于严格检查题号和选项。"""
    return unicodedata.normalize('NFKC', text)


def compact(text):
    """去掉排版差异，用于内容比对，不丢弃数字或文字。"""
    return re.sub(r'\s+', '', normalize(text)).replace('_', '')


def question_parts(text, kind):
    """拆分选项，遇到复杂图片选项时返回空值交给原图展示。"""
    if kind == 'boolean':
        return text, [{'text': '正确'}, {'text': '错误'}]
    markers = list(re.finditer(r'(?<![A-Za-z0-9])([A-D])[.、]', text))
    if [m[1] for m in markers] != list('ABCD'):
        return None
    options = [{'text': text[m.end():markers[i + 1].start() if i < 3 else len(text)].strip()}
               for i, m in enumerate(markers)]
    return text[:markers[0].start()].strip(), options


def inspect_pdf(doc, count):
    """按顺序识别题号、章节和资料组；结构不符时停止而非猜测。"""
    height = doc.pages[0].height
    lines, objects, anchors, headings, groups = [], [], [], [], []
    section = ''
    for pno, page in enumerate(doc.pages[1:-1], 1):
        for line in page.extract_text_lines():
            if line['top'] < TOP or line['bottom'] > BOTTOM:
                continue
            line = {**line, 'page': pno, 'at': pno * height + line['top'], 'text': normalize(line['text'])}
            lines.append(line)
            header = re.match(r'^[一二三四五六七八九十]+[.、]\s*([^:：]+)', line['text'])
            if header:
                section = ALIASES.get(header[1], header[1])
                assert section in SECTIONS, header[1]
                headings.append((line['at'] - 3, section))
            match = re.match(r'^(\d{1,3})[.、]', line['text'])
            if match and line['x0'] < 65:
                assert section, ('missing section', match[1])
                anchors.append((int(match[1]), line['at'] - 7, section))
            if section == '资料分析' and re.fullmatch(r'\([一二三四五六七八九十]+\)', line['text']):
                groups.append(line['at'] - 3)
        # 包含文字之外的横线、矢量图和嵌入公式，原图裁剪不遗漏这些内容。
        for item in page.images + page.curves + page.lines + page.rects:
            if TOP <= item['top'] <= item['bottom'] <= BOTTOM:
                objects.append({**item, 'page': pno, 'at': pno * height + item['top']})
    assert [a[0] for a in anchors] == list(range(1, count + 1)), ('question sequence', [a[0] for a in anchors])
    assert len(groups) in (3, 4), ('material groups', groups)
    material_ranges = []
    for i, start in enumerate(groups):
        end = groups[i + 1] if i + 1 < len(groups) else float('inf')
        members = [n for n, at, sec in anchors if start < at < end and sec == '资料分析']
        assert members and len(members) == 5, ('material questions', members)
        material_ranges.append((start, dict((n, at) for n, at, _ in anchors)[members[0]], members))
    assert sorted(n for _, _, ns in material_ranges for n in ns) == [n for n, _, sec in anchors if sec == '资料分析']
    return height, lines, objects, anchors, headings, material_ranges


def convert_pdf(source, audit):
    """保留公式和图表原貌，自动选择满足解码上限的最高清晰度。"""
    year = int(source.name[:4])
    variant = 'county' if '县级卷' in source.name else 'town' if '乡镇卷' in source.name else 'unified'
    label = f'{year}-{variant}'
    count = 90 if year >= 2024 else 100
    report = []
    with pdfplumber.open(source) as doc:
        height, lines, objects, anchors, headings, groups = inspect_pdf(doc, count)
        starts = dict((n, at) for n, at, _ in anchors)
        boundaries = [at for at, _ in headings] + [g[0] for g in groups]
        for dpi in (120, 110, 100, 90, 84):
            rendered, image_sizes, image_data = {}, {}, {}

            def elements(start, end):
                """选取题目范围内的文字和绘图对象，排除下一题与章节说明。"""
                return [l for l in lines if start <= l['at'] < end], [o for o in objects if start <= o['at'] < end]

            def render(start, end):
                """跨页题按页裁剪，保存全宽文字与题图，供插件原图查看。"""
                selected, extra = elements(start, end)
                images = []
                for pno in sorted({x['page'] for x in selected + extra}):
                    content = [x for x in selected + extra if x['page'] == pno]
                    top = max(TOP, start - pno * height, min(x['top'] for x in content) - 2)
                    bottom = min(BOTTOM, end - pno * height, max(x['bottom'] for x in content) + 2)
                    if pno not in rendered:
                        rendered[pno] = doc.pages[pno].to_image(resolution=dpi).original.convert('RGB')
                    scale = rendered[pno].width / doc.pages[pno].width
                    left = min(46, min(x['x0'] for x in content) - 2)
                    right = max(561, max(x['x1'] for x in content) + 2)
                    crop = rendered[pno].crop((int(left * scale), int(top * scale), int(right * scale), int(bottom * scale + 1)))
                    crop = crop.quantize(colors=128)
                    buf = io.BytesIO(); crop.save(buf, 'PNG', optimize=True)
                    data = buf.getvalue(); encoded = base64.b64encode(data).decode('ascii')
                    image_sizes[encoded] = crop.width * crop.height
                    image_data[hashlib.sha256(data).hexdigest()] = data
                    images.append(encoded)
                assert 0 < len(images) <= 8
                return images

            materials = {}
            for start, end, members in groups:
                text = '\n'.join(l['text'] for l in elements(start, end)[0])
                assert len(text) > 20 or elements(start, end)[1], (label, start, 'empty material')
                value = {'material': f'第{members[0]}—{members[-1]}题共用资料（原文、数字与图表见下图）。',
                         'materialImages': render(start, end), 'sourceMaterialText': text}
                for number in members:
                    materials[number] = value
            questions, report = [], []
            for number, start, section in anchors:
                end = starts.get(number + 1, (len(doc.pages) - 1) * height + TOP)
                end = min([end] + [at for at in boundaries if start < at < end])
                selected, extra = elements(start, end)
                text = '\n'.join(l['text'] for l in selected)
                assert re.match(rf'^{number}[.、]', text), (label, number, text[:100])
                text = re.sub(rf'^{number}[.、]\s*', '', text, count=1)
                kind = ('boolean' if number <= (5 if year == 2024 else 4) else
                        'multiple' if number in (range(11, 16) if year == 2024 else (9, 10)) else 'single') if year >= 2024 else 'single'
                parts = question_parts(text, kind)
                image_question = bool(extra) or section == '科学推理' or not parts or not parts[0] or any(not o['text'] for o in parts[1])
                q = {'id': f'gd-{label}-{number:03}', 'type': kind, 'section': section,
                     'sourceNumber': number, 'sourcePages': sorted({l['page'] + 1 for l in selected}), 'sourceText': text}
                if image_question:
                    q.update(stem=f'第{number}题（完整题干与选项见原题图）。', images=render(start, end),
                             options=[{'text': f'见原题图中 {ch} 项'} for ch in ('AB' if kind == 'boolean' else 'ABCD')])
                    if kind == 'boolean':
                        q['options'] = [{'text': '正确'}, {'text': '错误'}]
                else:
                    q.update(stem=parts[0], options=parts[1])
                if number in materials:
                    q.update(materials[number])
                questions.append(q)
                report.append({'number': number, 'section': section, 'type': kind, 'pages': q['sourcePages'],
                               'image': image_question, 'material': number in materials, 'text': text})
            if sum(image_sizes.values()) <= PIXELS:
                break
        assert sum(image_sizes.values()) <= PIXELS, (label, sum(image_sizes.values()))
        assert max(image_sizes.values(), default=0) <= 4_000_000
        directory = audit / label
        directory.mkdir(parents=True, exist_ok=True)
        for digest, data in image_data.items():
            (directory / f'{digest}.png').write_bytes(data)
        (directory / 'questions.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
        bank = {'formatVersion': 1, 'title': source.stem.replace('《行测》题', '《行测》').replace('《行测》试题', '《行测》'),
                'source': source.name, 'sourceSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                'notes': '用户提供的试卷。图形、公式和共用资料保留原图；空答案不判分。', 'questions': questions}
        print(json.dumps({'paper': label, 'count': count, 'dpi': dpi, 'pixels': sum(image_sizes.values()),
                          'sections': Counter(q['section'] for q in questions)}, ensure_ascii=False), flush=True)
        return bank


def write_bank(bank, output, section=''):
    """以文件内容定身份，原子生成目录前不覆盖旧题库文件。"""
    data = (json.dumps(bank, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    assert len(data) <= BYTES and 0 < len(bank['questions']) <= 500
    digest = hashlib.sha256(data).hexdigest()
    (output / f'{digest}.json').write_bytes(data)
    entry = {'id': digest, 'title': bank['title'], 'questionCount': len(bank['questions'])}
    if section:
        entry['section'] = section
    return entry


def image_sizes(question):
    """统计单题去重图片像素，分册不放宽插件的解码上限。"""
    values = question.get('images', []) + question.get('materialImages', [])
    values += [o['image'] for o in question['options'] if o.get('image')]
    result = {}
    for value in values:
        with Image.open(io.BytesIO(base64.b64decode(value))) as image:
            result[value] = image.width * image.height
    return result


def fingerprint(question):
    """仅合并内容完全相同的题，图题同时比对图片，避免误合并。"""
    text = question.get('sourceText') or question['stem'] + '\n' + '\n'.join(o['text'] for o in question['options'])
    material = question.get('sourceMaterialText', question.get('material', ''))
    images = question.get('images', []) + question.get('materialImages', [])
    payload = [question['type'], compact(text), compact(material), images]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False).encode()).hexdigest()


def answer_key(stem, options):
    """题干和各选项分别匹配，选项换序或内容不同均不套用答案。"""
    stem = re.sub(r'^【[^】]+】\s*', '', stem)
    return tuple(compact(s) for s in [stem] + options)


def references(output, directory):
    """仅汇集已提供解析及本地保存的公开答案事实，不复制外站解析。"""
    result = {}
    verbal = json.loads((output / f'{VERBAL}.json').read_text())
    for q in verbal['questions']:
        if q['id'] in {'gd-verbal-detail-018', 'gd-verbal-fill-018', 'gd-verbal-fill-104', 'gd-verbal-main-013', 'gd-verbal-sentence-003'}:
            continue  # 已有核查报告标记的争议及格式问题，不传播到新题库。
        key = answer_key(q['stem'], [o['text'] for o in q['options']])
        result[(None,) + key] = {'answer': q['answer'], 'explanation': q['explanation'], 'answerSource': q['answerSource']}
    if directory:
        for path in sorted(directory.glob('*.html.json')):
            match = re.fullmatch(r'zhenti-gd-(\d{4})(?:-(xj|xz))?\.html\.json', path.name)
            if not match:
                continue
            paper_key = match[1] + '-' + {'xj': 'county', 'xz': 'town', None: 'unified'}[match[2]]
            for q in json.loads(path.read_text()):
                answer = {'正确': 'A', '错误': 'B'}.get(q['answer'], q['answer'])
                if not re.fullmatch('[A-D]{1,4}', answer) or re.search('争议|待核|不确定', q['tag']):
                    continue
                if not q['options'] or any(not option.strip() for option in q['options']) or q['images']:
                    continue  # 图片题不能只按通用文字、题号或年份套答案。
                key = (paper_key,) + answer_key(q['stem'], q['options'])
                value = {'answer': answer, 'explanation': '参考选项来自公开回忆版题库，题干和选项顺序已匹配。原PDF未附解析，本题未提供独立解析。',
                         'answerSource': f"非官方参考（考未来）；2026-11-30核对题干、选项顺序；非逐题独立证明。\n{q['url']}"}
                if key in result and result[key].get('answer') != answer:
                    result[key] = {}  # 同一道题来源分歧时保留空答案。
                else:
                    result.setdefault(key, value)
    return result


def add_answers(bank, known):
    """只给完全匹配的题补参考答案，不按题号盲填，不修改既有卷。"""
    name = bank['source']
    paper_key = name[:4] + '-' + ('county' if '县级卷' in name else 'town' if '乡镇卷' in name else 'unified')
    for q in bank['questions']:
        for field in ('answer', 'explanation', 'answerSource'):
            q.pop(field, None)
        parts = question_parts(q['sourceText'], q['type'])
        if parts and all(o['text'] for o in parts[1]):
            key = answer_key(parts[0], [o['text'] for o in parts[1]])
            verbal, public = known.get((None,) + key), known.get((paper_key,) + key)
            if verbal and public and verbal['answer'] != public['answer']:
                continue
            match = verbal or public
            if match and (q['type'] == 'multiple') == (len(match['answer']) > 1):
                q.update(match)


def section_banks(papers, output):
    """生成按板块去重的分册，题源与各套卷身份独立保留。"""
    by_section = {s: {} for s in SECTIONS}
    for entry, bank in papers:
        for index, question in enumerate(bank['questions']):
            q = copy.deepcopy(question)
            if entry['id'] in LEGACY:
                q['section'] = ('政治理论' if index < 10 else '常识' if index < 15 else '言语理解' if index < 30 else
                                '数量关系' if index < 45 else '判断推理' if index < 65 else '科学推理' if index < 70 else '资料分析')
            section = q['section']
            key = fingerprint(q)
            source = f"{bank['title']} 第{index + 1}题"
            if key in by_section[section]:
                previous = by_section[section][key]
                previous['sourcePapers'].append(source)
                if q.get('answer') and not previous.get('answerConflict'):
                    if previous.get('answer') and previous['answer'] != q['answer']:
                        previous.update(answer='', answerConflict=True, explanation='相同题的参考答案存在分歧，暂不判分。')
                        previous['answerSource'] = previous.get('answerSource', '') + '\n' + q.get('answerSource', '')
                    elif not previous.get('answer'):
                        previous.update({k: q[k] for k in ('answer', 'explanation', 'answerSource') if k in q})
                continue
            q['id'] = 'archive-' + key[:32]
            q['sourcePapers'] = [source]
            q['stem'] = f'【{source}】\n' + q['stem']
            by_section[section][key] = q
    result, stats = [], {}
    for section, unique in by_section.items():
        batches, current, pixels, size = [], [], {}, 0
        for q in unique.values():
            images = image_sizes(q)
            new_pixels = sum(v for k, v in images.items() if k not in pixels)
            length = len(json.dumps(q, ensure_ascii=False, indent=4).encode())
            if current and (len(current) >= 150 or sum(pixels.values()) + new_pixels > PIXELS or size + length > BYTES - 100_000):
                batches.append(current); current, pixels, size = [], {}, 0
            current.append(q); pixels.update(images); size += length
        if current:
            batches.append(current)
        stats[section] = {'unique': len(unique), 'volumes': len(batches)}
        for i, batch in enumerate(batches, 1):
            title = f'2017—2026广东行测 · {section} · 第{i:02}册（共{len(batches)}册）'
            result.append(write_bank({'formatVersion': 1, 'title': title, 'questions': batch}, output, section))
    return result, stats


def main():
    """导入近十年试卷并生成可审计目录，已发行原卷保持不变。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path, help='practice/papers directory with existing released banks')
    parser.add_argument('--audit', required=True, type=Path)
    parser.add_argument('--reuse', action='store_true', help='Reuse already converted PDFs with identical source hashes')
    parser.add_argument('--reference-dir', type=Path, help='Private, inspected reference answer facts in *.html.json')
    args = parser.parse_args()
    args.audit.mkdir(parents=True, exist_ok=True)
    index_path = args.output / 'index.json'
    previous = json.loads(index_path.read_text())
    known_answers = references(args.output, args.reference_dir)
    if not (args.audit / 'original-index.json').exists():
        (args.audit / 'original-index.json').write_bytes(index_path.read_bytes())
    existing = {}
    for entry in previous:
        if entry.get('section'):
            continue
        bank = json.loads((args.output / f"{entry['id']}.json").read_text())
        if bank.get('sourceSha256'):
            existing[bank['sourceSha256']] = (entry, bank)
    for digest, identity in LEGACY_SOURCES.items():
        bank = json.loads((args.output / f'{identity}.json').read_text())
        existing[digest] = ({'id': identity, 'title': bank['title'], 'questionCount': len(bank['questions'])}, bank)
    papers, seen = [], set()
    for source in sorted(args.source.glob('*.pdf'), reverse=True):
        if not re.match(r'20(1[7-9]|2[0-6])年广东省公务员录用考试', source.name):
            continue
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        known = existing.get(digest)
        if known and (known[0]['id'] in LEGACY or args.reuse):
            entry, bank = known
        else:
            bank = convert_pdf(source, args.audit)
        if not known or known[0]['id'] not in LEGACY:
            add_answers(bank, known_answers)
            entry = write_bank(bank, args.output)
        effective = copy.deepcopy(bank)
        answers_path = Path(__file__).resolve().parents[1] / 'plugin/src/main/resources/practice/answers' / f"{entry['id']}.json"
        if answers_path.exists():
            overlay = json.loads(answers_path.read_text())
            for q in effective['questions']:
                if q['id'] in overlay:
                    item = overlay[q['id']]
                    q.update({k: v for k, v in item.items() if k != 'source'})
                    q['answerSource'] = item['source']
        papers.append((entry, effective))
    assert len(papers) == 15 and sum(len(b['questions']) for _, b in papers) == 1470
    sections, stats = section_banks(papers, args.output)
    verbal = next(e for e in previous if e['id'] == VERBAL)
    verbal = {**verbal, 'section': '言语理解'}
    catalog = [e for e, _ in papers] + sections + [verbal]
    temp = index_path.with_suffix('.tmp')
    temp.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
    temp.replace(index_path)
    report = {'papers': [e for e, _ in papers], 'paperQuestions': 1470, 'sections': stats,
              'referenceAnswers': sum(bool(q.get('answer')) for _, b in papers for q in b['questions']),
              'catalogEntries': len(catalog), 'preserved': sorted(LEGACY | {VERBAL})}
    (args.audit / 'manifest.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
