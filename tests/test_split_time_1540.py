import unittest
from documents import parse
from evidence import guarded_evidence
from evaluation.synthetic_split_time_1540 import cases


class SplitTimeTests(unittest.TestCase):
    def test_development_with_condition_owner_and_permission_controls(self):
        for row in cases('development'):
            with self.subTest(row['name']):
                blocks,_=parse('synthetic.txt',row['source'].encode())
                offers,_=guarded_evidence(row['question'],blocks,source_blocks=blocks)
                self.assertEqual([o['quote'] for o in offers],[row['expected_quote']] if row['expected_quote'] else [])

    def test_a_quoted_interrogative_name_keeps_its_identity(self):
        blocks,_=parse('synthetic.txt','매도인은 2353-05-18까지 「어떻게되는가요」를 교부한다.'.encode())
        for label,expected in [('어떻게되는가요',['2353-05-18까지']),('어떻게되는지요',[])]:
            offers,_=guarded_evidence(f'매도인의 「{label}」 교부 기한은 언제 인가요?',blocks,source_blocks=blocks)
            self.assertEqual([o['quote'] for o in offers],expected)
