import unittest

from documents import parse
from evidence import guarded_evidence
from evaluation.synthetic_query_scope_1540 import cases


class QueryScopeTests(unittest.TestCase):
    def inspect(self,source,question):
        blocks,_=parse('synthetic.txt',source.encode())
        return guarded_evidence(question,blocks,source_blocks=blocks)

    def test_development_requests_and_timed_condition_controls(self):
        for row in cases('development'):
            with self.subTest(row['name']):
                offers,_=self.inspect(row['source'],row['question'])
                self.assertEqual([o['quote'] for o in offers],[row['expected_quote']] if row['expected_quote'] else [])

    def test_courteous_words_inside_literal_names_remain_part_of_the_object(self):
        raw='구매자는 2333-02-19까지 「알려주시겠어요」를 제출한다.'
        offers,_=self.inspect(raw,'구매자의 「알려주시겠어요」 제출 기한을 알려주시겠어요?')
        self.assertEqual([o['quote'] for o in offers],['2333-02-19까지'])
        offers,_=self.inspect(raw,'구매자의 「확인해주시겠어요」 제출 기한을 알려주시겠어요?')
        self.assertEqual(offers,[])

    def test_explicit_references_do_not_become_independent_because_they_have_dates(self):
        raw=('제1조 (보고서 제출) 구매자는 2333-02-19까지 검증보고서를 제출한다.\n'
             '제2조 (예외) 제1조에도 불구하고 검사가 끝난 경우 구매자는 2333-03-22까지 확인서를 제출한다.')
        offers,review=self.inspect(raw,'구매자의 검증보고서 제출 기한을 알려 주실래요?')
        self.assertEqual(offers,[])
        self.assertTrue(review)
