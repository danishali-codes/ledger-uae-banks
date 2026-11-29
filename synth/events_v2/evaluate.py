"""Aggregate event and extraction evaluation without logging SMS or field values.

Predictions have an id, events (same schema fields), and abstain boolean. For a
real benchmark, gold event annotation and independent adjudication are required.
"""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path

def load(path):
    opener=gzip.open if str(path).endswith('.gz') else open
    result={}
    with opener(path,'rt',encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line)
            if row['id'] in result:raise ValueError('Duplicate example ID in evaluation input')
            result[row['id']]=row
    return result

def score(gold,predicted):
    if set(gold)!=set(predicted):raise ValueError('Prediction and gold IDs must match exactly')
    correct=Counter();total=Counter();span_tp=span_fp=span_fn=0;accepted=accepted_correct=0;rows_exact=0;hallucinated=0
    financial_accepted=financial_correct=false_booked=0
    for identifier,target in gold.items():
        guess=predicted[identifier]
        truth_events=target['events'];guess_events=guess.get('events',[])
        # Event order follows textual mention order; no matching against hidden model IDs.
        whole=len(truth_events)==len(guess_events)
        total['event_count']+=1;correct['event_count']+=whole
        for i,event in enumerate(truth_events):
            other=guess_events[i] if i<len(guess_events) else {}
            for name in ('kind','direction','status','ledger_action','ledger_effect'):
                total[name]+=1;ok=event[name]==other.get(name);correct[name]+=ok;whole=whole and ok
            for role,value in event['fields'].items():
                # Report present and missing fields separately; nulls must not inflate extraction accuracy.
                label='missing:'+role if value is None else 'present:'+role
                total[label]+=1;ok=other.get('fields',{}).get(role)==value
                correct[label]+=ok;whole=whole and ok
                if value is None and other.get('fields',{}).get(role) is not None:hallucinated+=1
            extra=sum(v is not None for k,v in other.get('fields',{}).items() if k not in event['fields'])
            hallucinated+=extra;whole=whole and extra==0
        truth_ids={e['id']:i for i,e in enumerate(truth_events)}
        guess_ids={e.get('id'):i for i,e in enumerate(guess_events)}
        target_spans={(truth_ids[s['event_id']],s['role'],s['start'],s['end']) for s in target['entities']}
        guess_spans={(guess_ids.get(s['event_id'],-1),s['role'],s['start'],s['end']) for s in guess.get('entities',[])}
        span_tp+=len(target_spans&guess_spans);span_fp+=len(guess_spans-target_spans);span_fn+=len(target_spans-guess_spans)
        rows_exact+=whole
        if not guess.get('abstain',True):accepted+=1;accepted_correct+=whole
        if not guess.get('abstain',True) and any(e.get('ledger_action')=='record' for e in guess_events):
            financial_accepted+=1;financial_correct+=whole
            if not any(e['ledger_action']=='record' for e in truth_events):false_booked+=1
    precision=span_tp/(span_tp+span_fp) if span_tp+span_fp else None
    recall=span_tp/(span_tp+span_fn) if span_tp+span_fn else None
    return {'n':len(gold),'hallucinated_field_count':hallucinated,'field_accuracy':{k:{'correct':correct[k],'n':v,'accuracy':correct[k]/v} for k,v in total.items()},
            'span_precision':precision,'span_recall':recall,'span_f1':2*span_tp/(2*span_tp+span_fp+span_fn) if 2*span_tp+span_fp+span_fn else None,
            'whole_record_exact_match':rows_exact/len(gold) if gold else None,'auto_accepted_n':accepted,
            'auto_accept_coverage':accepted/len(gold) if gold else None,
            'auto_accept_record_precision':accepted_correct/accepted if accepted else None,
            'financial_auto_accepted_n':financial_accepted,
            'financial_auto_accept_record_precision':financial_correct/financial_accepted if financial_accepted else None,
            'false_booked_nonfinancial_or_unsettled_messages':false_booked,
            'limits':'Acceptance precision is a point estimate, not a confidence bound. Report by bank/language/type and evaluate real unseen formats separately.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--gold',type=Path,required=True);p.add_argument('--predictions',type=Path,required=True)
    args=p.parse_args();print(json.dumps(score(load(args.gold),load(args.predictions)),indent=2))
