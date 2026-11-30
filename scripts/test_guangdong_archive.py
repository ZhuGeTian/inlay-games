"""Synthetic import regressions; no private PDFs or network required."""
import json
import tempfile
import unittest
from pathlib import Path

from convert_guangdong_archive import answer_key, fingerprint, question_parts, section_banks


class ArchiveTest(unittest.TestCase):
    def test_options_preserve_order_and_missing_image_choices_fall_back(self):
        """行内、跨行选项可拆分，缺选项或重复标签必须回退原图。"""
        stem, options = question_parts('题干\nA.甲 B.乙\nC.丙\nD.丁', 'single')
        self.assertEqual(stem, '题干')
        self.assertEqual([o['text'] for o in options], ['甲', '乙', '丙', '丁'])
        self.assertIsNone(question_parts('题干 A.甲 C.丙 D.丁', 'single'))
        self.assertIsNone(question_parts('题干 A.甲 A.乙 C.丙 D.丁', 'single'))
        self.assertEqual(len(question_parts('判断题', 'boolean')[1]), 2)
        self.assertNotEqual(answer_key(stem, ['甲', '乙']), answer_key(stem, ['乙', '甲']))

    def test_graphs_and_shared_material_are_part_of_identity(self):
        """通用图题题干、相同问题但不同资料不得被误合并。"""
        q = {'type': 'single', 'stem': '选择正确的图形', 'options': [{'text': ch} for ch in 'ABCD']}
        self.assertNotEqual(fingerprint({**q, 'images': ['one']}), fingerprint({**q, 'images': ['two']}))
        self.assertNotEqual(fingerprint({**q, 'material': '2020年10人'}), fingerprint({**q, 'material': '2021年20人'}))

    def test_volumes_keep_every_unique_question_and_duplicate_provenance(self):
        """跨卷相同题只留一份，分册不丢题，并记录全部题源。"""
        questions = [{'id': f'q{i}', 'type': 'single', 'section': '常识', 'stem': f'题目{i}',
                      'options': [{'text': ch} for ch in 'ABCD']} for i in range(151)]
        papers = [({'id': 'a'}, {'title': '2019县级', 'questions': questions}),
                  ({'id': 'b'}, {'title': '2019乡镇', 'questions': [questions[0]]})]
        with tempfile.TemporaryDirectory() as directory:
            entries, stats = section_banks(papers, Path(directory))
            self.assertEqual(stats['常识'], {'unique': 151, 'volumes': 2})
            self.assertEqual([e['questionCount'] for e in entries], [150, 1])
            banks = [json.loads(Path(directory, e['id'] + '.json').read_text()) for e in entries]
            actual = [q for b in banks for q in b['questions']]
            self.assertEqual(len({q['id'] for q in actual}), 151)
            self.assertEqual(actual[0]['sourcePapers'], ['2019县级 第1题', '2019乡镇 第1题'])

    def test_disputed_duplicate_answers_stay_ungraded(self):
        """同题答案冲突后留空，后续重复来源不能重新覆盖为可判分答案。"""
        q = {'id': 'q1', 'type': 'single', 'section': '常识', 'stem': '同题',
             'options': [{'text': ch} for ch in 'ABCD'], 'explanation': '来源说明', 'answerSource': '参考来源'}
        papers = [({'id': str(i)}, {'title': f'卷{i}', 'questions': [{**q, 'answer': answer}]})
                  for i, answer in enumerate(['A', 'B', 'A'])]
        with tempfile.TemporaryDirectory() as directory:
            entries, _ = section_banks(papers, Path(directory))
            bank = json.loads(Path(directory, entries[0]['id'] + '.json').read_text())
            self.assertEqual(bank['questions'][0]['answer'], '')
            self.assertEqual(len(bank['questions'][0]['sourcePapers']), 3)


if __name__ == '__main__':
    unittest.main()
