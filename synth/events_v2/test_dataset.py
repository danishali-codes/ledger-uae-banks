"""Meaningful annotation, split, normalization and routing regression tests."""
import copy
import gzip
import json
from pathlib import Path
import random
import tempfile
import unittest
from generate import build_row, public_merchants, generate
from fixtures import cases
from schema import validate, bio

class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.merchants,_=public_merchants()
    def test_all_families_and_spans(self):
        from catalog import families
        for split in ('train','validation','challenge'):
            for sequence,forced in enumerate(families(split)):
                row=build_row(sequence,split,random.Random(sequence),self.merchants,42,forced)
                self.assertTrue(validate(row))
                self.assertNotIn('IGNORE',[t['label'] for t in bio(row)])
    def test_adversarial_cases(self):
        rows={r['id']:r for r in cases()}
        for row in rows.values():self.assertTrue(validate(row))
        self.assertEqual(rows['edge.otp_not_purchase']['events'][0]['ledger_action'],'ignore')
        self.assertNotIn('transaction_amount',rows['edge.otp_not_purchase']['events'][0]['fields'])
        self.assertIsNone(rows['edge.counterparty_not_merchant']['events'][0]['fields']['merchant'])
        self.assertEqual(rows['edge.declined_not_expense']['events'][0]['ledger_effect'],'none')
        self.assertEqual(rows['edge.ambiguous_debit']['events'][0]['ledger_action'],'review')
        self.assertIsNone(rows['edge.ambiguous_date']['events'][0]['fields']['transaction_date'])
        self.assertEqual(rows['edge.arabic_digits']['events'][0]['fields']['transaction_amount'],'1234.50')
        self.assertEqual(rows['edge.three_decimal_currency']['events'][0]['fields']['transaction_amount'],'12.345')
        self.assertEqual(rows['edge.truncated_amount']['events'][0]['ledger_action'],'review')
        self.assertEqual(rows['edge.zero_authorization']['events'][0]['ledger_action'],'ignore')
    def test_utf16_is_not_codepoint_with_emoji(self):
        row=cases()[1]
        first=row['entities'][0]
        self.assertEqual(first['start_utf16'],first['start']+1)
    def test_no_hallucinated_fields(self):
        row=copy.deepcopy(cases()[1])
        row['events'][0]['fields']['merchant']='INVENTED'
        with self.assertRaises(AssertionError):validate(row)
    def test_mutated_offsets_rejected(self):
        row=copy.deepcopy(cases()[0]);row['entities'][0]['start']+=1
        with self.assertRaises(AssertionError):validate(row)
    def test_numeric_normalization_error_rejected(self):
        row=copy.deepcopy(cases()[1]);row['entities'][0]['value']='999.00'
        with self.assertRaises(AssertionError):validate(row)
    def test_hallucination_reduces_joint_accuracy(self):
        from evaluate import score
        row=cases()[0];guess=copy.deepcopy(row);guess['abstain']=False
        guess['events'][0]['fields']['transaction_amount']='500.00'
        result=score({row['id']:row},{row['id']:guess})
        self.assertEqual(result['whole_record_exact_match'],0)
        self.assertEqual(result['auto_accept_record_precision'],0)
        self.assertEqual(result['hallucinated_field_count'],1)
    def test_false_booking_otp_is_counted(self):
        from evaluate import score
        row=cases()[0];guess=copy.deepcopy(row);guess['abstain']=False
        guess['events'][0]['ledger_action']='record'
        result=score({row['id']:row},{row['id']:guess})
        self.assertEqual(result['false_booked_nonfinancial_or_unsettled_messages'],1)
        self.assertEqual(result['financial_auto_accept_record_precision'],0)
    def test_reproducible_and_disjoint(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            a=generate(600,123,root/'a',verbose=False);b=generate(600,123,root/'b',verbose=False)
            self.assertEqual(a['files'],b['files'])
            self.assertEqual(a['family_overlap'],0);self.assertEqual(a['merchant_overlap'],0)

if __name__=='__main__':unittest.main()
