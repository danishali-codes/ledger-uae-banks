"""Shared ontology and strict checks; no private-data dependencies."""
import re
from decimal import Decimal
from datetime import date, time

VERSION='2.0.0'
KINDS=('purchase','transfer','cash_withdrawal','cash_deposit','salary','bill_payment','refund','reversal',
       'fee','interest','card_payment','otp','offer','statement','payment_due','balance',
       'security_alert','account_notice','delivery','appointment','personal','unknown')
FINANCIAL=set(KINDS[:11])
CURRENCIES={'AED':2,'USD':2,'EUR':2,'GBP':2,'SAR':2,'QAR':2,'KWD':3,'BHD':3,'OMR':3}
ALIASES={'AED':('AED','د.إ'),'USD':('USD','US$'),'EUR':('EUR','€'),'GBP':('GBP','£'),
         'SAR':('SAR',),'QAR':('QAR',),'KWD':('KWD',),'BHD':('BHD',),'OMR':('OMR',)}
ROLES=('merchant','counterparty','transaction_amount','transaction_currency','balance_amount','balance_currency',
       'original_amount','original_currency','fee_amount','fee_currency','fx_rate','transaction_date','transaction_time',
       'card_last4','account_last4','reference','otp_code','due_amount','due_currency','due_date','order_id','tracking_id',
       'requested_amount','requested_currency','offer_amount','offer_currency','discount_percent','appointment_date','appointment_time')
ROLES=ROLES+('event_status',)

def utf16_offset(text, offset):
    return len(text[:offset].encode('utf-16-le'))//2

def policy(event):
    """A reference routing policy, not a calibrated model confidence score."""
    kind,status,fields=event['kind'],event['status'],event['fields']
    if event.get('review_reasons'):return 'review'
    if kind=='unknown':return 'review'
    if kind not in FINANCIAL or status in ('declined','pending','scheduled','requested'):
        return 'ignore'
    if status=='unknown':return 'review'
    if kind=='card_payment':return 'review'  # Account reconciliation required; never infer an expense.
    if not fields.get('transaction_amount') or not fields.get('transaction_currency'):return 'review'
    if kind in ('purchase','bill_payment') and not fields.get('merchant'):return 'review'
    return 'record'

def effect(event):
    if event['kind']=='unknown':return 'unknown'
    if event['kind'] in FINANCIAL and event['status']=='unknown':return 'unknown'
    if event['status'] in ('declined','pending','scheduled','requested'):return 'none'
    return {'purchase':'expense','bill_payment':'expense','fee':'expense','transfer':'transfer',
            'cash_withdrawal':'cash_movement','cash_deposit':'cash_movement','salary':'income','interest':'income',
            'refund':'refund','reversal':'reversal','card_payment':'transfer'}.get(event['kind'],'none')

def tokens(text):
    # Tokenization is a function of text alone, never gold entity boundaries.
    return list(re.finditer(r'[^\W\d_]+|\d+(?:[.,٫٬]\d+)*|[^\s]',text,re.UNICODE))

def bio(row):
    result=[]
    for match in tokens(row['text']):
        overlaps=[s for s in row['entities'] if s['start']<match.end() and s['end']>match.start()]
        if not overlaps:label='O'
        elif len(overlaps)!=1 or not (overlaps[0]['start']<=match.start()<match.end()<=overlaps[0]['end']):
            label='IGNORE'
        else:
            entity=overlaps[0]
            label=('B-' if match.start()==entity['start'] else 'I-')+entity['role'].upper()
        result.append({'text':match.group(),'start':match.start(),'end':match.end(),'label':label})
    return result

def validate(row):
    assert row['schema_version']==VERSION
    assert row['split'] in ('train','validation','challenge')
    assert row['text'] and row['events']
    text=row['text']
    ids=set()
    events={e['id']:e for e in row['events']}
    assert len(events)==len(row['events'])
    scopes={r['event_id']:r for r in row['event_ranges']}
    assert set(scopes)==set(events)
    assert len(scopes)==len(row['event_ranges'])
    previous_scope_end=0
    for scope in scopes.values():
        assert 0<=scope['start']<scope['end']<=len(text)
        assert scope['start']>=previous_scope_end
        previous_scope_end=scope['end']
        assert utf16_offset(text,scope['start'])==scope['start_utf16']
        assert utf16_offset(text,scope['end'])==scope['end_utf16']
    last_end=0
    for span in row['entities']:
        assert span['id'] not in ids
        ids.add(span['id'])
        assert span['event_id'] in events and span['role'] in ROLES
        assert 0<=span['start']<span['end']<=len(text)
        assert span['start']>=last_end,'Overlapping entity spans are not supported'
        assert scopes[span['event_id']]['start']<=span['start']<span['end']<=scopes[span['event_id']]['end']
        last_end=span['end']
        assert text[span['start']:span['end']]==span['text']
        assert utf16_offset(text,span['start'])==span['start_utf16']
        assert utf16_offset(text,span['end'])==span['end_utf16']
        value=span['value']
        if span['role'].endswith('_amount'):
            assert Decimal(value)>=0
            raw=span['text'].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')).replace(',','')
            assert Decimal(raw)==Decimal(value),'Incorrect numeric normalization'
        if span['role'].endswith('_currency'):
            assert value in CURRENCIES
            assert span['text'] in ALIASES[value]
        if span['role'] in ('discount_percent','fx_rate'):
            raw=span['text'].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')).replace(',','')
            assert Decimal(raw)==Decimal(value)
        if span['role'].endswith('_date'):
            date.fromisoformat(value)
            raw=span['text'].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
            if '/' in raw:
                day,month,year=map(int,raw.split('/'))
                assert day>12,'Do not label a numerically ambiguous date without explicit locale'
                assert date(year,month,day).isoformat()==value
            else:assert date.fromisoformat(raw).isoformat()==value
        if span['role'].endswith('_time'):
            time.fromisoformat(value)
            raw=span['text'].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
            assert time.fromisoformat(raw)==time.fromisoformat(value)
        if span['role'].endswith('_last4'):assert re.fullmatch(r'\d{4}',value)
    for event in row['events']:
        assert event['kind'] in KINDS
        assert event['direction'] in ('in','out','internal','unknown','none')
        assert event['status'] in ('posted','pending','declined','reversed','scheduled','requested','not_applicable','unknown')
        assert event['ledger_action']==policy(event)
        assert event['ledger_effect']==effect(event)
        for role,value in event['fields'].items():
            assert role in ROLES
            evidence=[s for s in row['entities'] if s['event_id']==event['id'] and s['role']==role]
            if value is None:
                assert not evidence
            else:
                assert evidence and all(s['value']==value for s in evidence)
                assert event['evidence'][role]==[s['id'] for s in evidence]
        assert set(event['missing_fields'])=={k for k,v in event['fields'].items() if v is None}
    assert row['provenance']['private_data_used'] is False
    assert row['provenance']['format_status']=='independently_authored_illustrative'
    return True
