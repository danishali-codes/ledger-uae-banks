"""Generate public-only, span-annotated SMS. Uses no private messages or templates."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
import gzip
import hashlib
import json
from pathlib import Path
import random
import re
import string
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
from catalog import CATALOG, families, family_id
from schema import VERSION, KINDS, FINANCIAL, CURRENCIES, ALIASES, ROLES, utf16_offset, validate, bio, policy, effect

DIGITS=str.maketrans('0123456789.,','٠١٢٣٤٥٦٧٨٩٫٬')
PROFILE={'AE':('AED','Asia/Dubai'),'SA':('SAR','Asia/Riyadh'),'QA':('QAR','Asia/Qatar'),
         'KW':('KWD','Asia/Kuwait'),'BH':('BHD','Asia/Bahrain'),'OM':('OMR','Asia/Muscat')}
AMBIGUOUS={'amazon','amazon.ae','noon','careem','paypal','tabby','tamara','apple','google','lulu','carrefour'}
STATUS={'en':{'posted':'posted','declined':'declined; no funds debited','pending':'pending authorization; not settled','reversed':'reversed'},
        'ar':{'posted':'تم التنفيذ','declined':'مرفوضة ولم تخصم أموال','pending':'تفويض معلق ولم تتم التسوية','reversed':'تم العكس'}}
SPLITS=('train','validation','challenge')

def digest(value):return hashlib.sha256(value.encode('utf-8')).hexdigest()

def public_merchants():
    source=ROOT/'synth/gazetteer/merchants.csv'
    rows=[]
    with source.open(encoding='utf-8',newline='') as stream:
        for row in csv.DictReader(stream):
            if row['training_eligible'].lower()!='true':continue
            assert row['license'] in ('CC0-1.0','project-authored','project-owned')
            # Keep merchant identities disjoint as an additional stress test.
            bucket=int(digest(row['brand'].casefold())[:8],16)%10
            row['split']='train' if bucket<7 else 'validation' if bucket<9 else 'challenge'
            rows.append(row)
    return rows,hashlib.sha256(source.read_bytes()).hexdigest()

def surface(value,language,rng):
    text=str(value)
    if language=='ar' and rng.random()<.55:text=text.translate(DIGITS)
    return text

def cash(value,currency,language,rng):
    places=CURRENCIES[currency]
    number=Decimal(value).quantize(Decimal(10)**-places,rounding=ROUND_HALF_UP)
    return (format(number,f',.{places}f') if rng.random()<.5 else format(number,f'.{places}f')),str(number)

def values_for(rng,scenario,language,split,merchants,index):
    country=rng.choices(list(PROFILE),[80,6,4,3,3,4])[0]
    currency,tz=PROFILE[country]
    if rng.random()<.12:currency=rng.choice(['USD','EUR','GBP','AED'])
    category=rng.choice(sorted({r['category'] for r in merchants}))
    options=[r for r in merchants if r['split']==split and r['category']==category]
    merchant=rng.choice(options) if options else None
    if scenario=='bill_payment':
        options=[r for r in merchants if r['split']==split and r['category']=='Utilities_Telecom']
        merchant=rng.choice(options) if options else None
    fictional=rng.random()<.18 or merchant is None
    descriptor=(f'SYNTH BUSINESS {rng.randrange(100,9999)}' if fictional else merchant['descriptor'])
    if not fictional and rng.random()<.25:descriptor=descriptor+' '+str(rng.randrange(1,999))
    if rng.random()<.2:descriptor=descriptor.lower()
    at=datetime(2026,1,1,8,0)+timedelta(seconds=rng.randrange(300*86400))
    amount=Decimal(rng.randrange(1,2000000))/100
    if scenario in ('fee','interest'):amount=Decimal(rng.randrange(1,50000))/100
    if scenario=='salary':amount=Decimal(rng.randrange(100000,5000000))/100
    data={}
    def setv(role,text,value=None):data[role]={'text':text,'value':str(text) if value is None else str(value)}
    for role,n,c in [('transaction_amount',amount,currency),('balance_amount',amount+Decimal(rng.randrange(1,9000000))/100,currency),
                     ('fee_amount',Decimal(rng.randrange(0,5000))/100,currency),('requested_amount',amount,currency),
                     ('offer_amount',amount,currency),('due_amount',amount,currency)]:
        displayed,normalized=cash(n,c,language,rng)
        setv(role,surface(displayed,language,rng),normalized)
        setv(role.replace('_amount','_currency'),rng.choice(ALIASES[c]),c)
    setv('merchant',descriptor)
    setv('counterparty',f'SYNTHETIC BENEFICIARY {rng.randrange(100,9999)}')
    for role in ('card_last4','account_last4'):
        value=f'{rng.randrange(10000):04}'
        setv(role,surface(value,language,rng),value)
    setv('otp_code',surface(f'{rng.randrange(1000000):06}',language,rng))
    # OTP normalization uses ASCII while preserving leading zeros.
    data['otp_code']['value']=data['otp_code']['text'].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
    for role,dt in [('transaction_date',at),('due_date',at+timedelta(days=14)),('appointment_date',at+timedelta(days=3))]:
        displayed=dt.strftime('%Y-%m-%d') if rng.random()<.5 or dt.day<=12 else dt.strftime('%d/%m/%Y')
        setv(role,surface(displayed,language,rng),dt.date().isoformat())
    for role in ('transaction_time','appointment_time'):
        setv(role,surface(at.strftime('%H:%M'),language,rng),at.strftime('%H:%M'))
    for role,prefix in [('reference','SYNR'),('order_id','SYNO'),('tracking_id','SYNT')]:
        setv(role,f'{prefix}{rng.randrange(10**9):09}')
    percent=str(rng.choice([5,10,15,20,25,30,50]))
    setv('discount_percent',surface(percent,language,rng),percent)
    metadata={'country_scenario':country,'timezone_scenario':tz,'merchant_source':'project:fictional_business' if fictional else merchant['source'],
              'merchant_license':'project-authored' if fictional else merchant['license'],
              'merchant_identity':None if fictional else merchant['brand'],
              'category':None if fictional or merchant['brand'].casefold() in AMBIGUOUS else merchant['category'],
              'received_at':(at+timedelta(seconds=rng.randrange(1,180))).replace(tzinfo=timezone.utc).isoformat(),
              'category_status':'unknown_or_ambiguous' if fictional or merchant['brand'].casefold() in AMBIGUOUS else 'synthetic_merchant_mapping'}
    return data,metadata

def event_for(scenario,index,rng):
    kind='transfer' if scenario.startswith('transfer_') or scenario=='standing_order' else scenario
    direction=('out' if scenario in ('purchase','transfer_out','standing_order','cash_withdrawal','bill_payment','fee') else
               'in' if scenario in ('transfer_in','cash_deposit','salary','refund','reversal','interest') else
               'unknown' if scenario in ('unknown','card_payment') else 'none')
    status='posted' if kind in FINANCIAL else 'requested' if kind=='otp' else 'not_applicable'
    if kind in ('purchase','bill_payment') or (scenario=='transfer_out' and index!=2):
        status=rng.choices(['posted','pending','declined'],[76,12,12])[0]
    if kind=='reversal':status='reversed'
    if scenario=='standing_order':status='scheduled'
    if kind=='unknown':
        status='posted' if index==0 else 'unknown'
        direction='out' if index==0 else 'unknown'
    return {'id':'','kind':kind,'direction':direction,'status':status,'fields':{},'evidence':{},'missing_fields':[],'review_reasons':[]}

class Builder:
    def __init__(self):self.text='';self.spans=[]
    def literal(self,value):self.text+=value
    def field(self,role,item,event_id):
        start=len(self.text);self.text+=item['text']
        self.spans.append({'id':f's{len(self.spans)}','event_id':event_id,'role':role,'start':start,'end':len(self.text),'text':item['text'],'value':item['value']})
    def render(self,pattern,values,event_id):
        for literal,field,format_spec,conversion in string.Formatter().parse(pattern):
            self.literal(literal)
            if field:
                if field in values:self.field(field,values[field],event_id)
                else:self.literal('—')

def finalize(builder,events,expected):
    for span in builder.spans:
        span['start_utf16']=utf16_offset(builder.text,span['start'])
        span['end_utf16']=utf16_offset(builder.text,span['end'])
    for event in events:
        relevant=expected[event['id']]
        spans=[s for s in builder.spans if s['event_id']==event['id']]
        event['fields']={role:None for role in sorted(relevant)}
        event['evidence']={}
        for span in spans:
            role=span['role']
            event['fields'][role]=span['value']
            event['evidence'].setdefault(role,[]).append(span['id'])
        if event['kind'] in FINANCIAL and 'event_status' in relevant and not event['fields'].get('event_status'):
            event['status']='unknown'
        event['missing_fields']=[k for k,v in event['fields'].items() if v is None]
        event['ledger_action']=policy(event)
        event['ledger_effect']=effect(event)

def build_row(sequence,split,rng,merchants,seed,forced=None):
    scenario,language,index=forced or rng.choice(families(split))
    scenarios=[scenario]
    if forced is None and rng.random()<.15:
        pair={'purchase':'refund','transfer_out':'fee','salary':'balance','otp':'offer'}
        if scenario in pair:scenarios.append(pair[scenario])
    builder=Builder();events=[];expected={};used=[];sources=[];difficulty=[];received=None;ranges=[]
    if rng.random()<.12:
        builder.literal('🔔 ');difficulty.append('non_bmp_unicode')
    if language=='mixed':builder.literal('تنبيه مصرفي / ')
    for event_index,scenario in enumerate(scenarios):
        event=event_for(scenario,index,rng);event['id']=f'e{event_index}'
        data,meta=values_for(rng,scenario,language,split,merchants,index)
        received=received or meta['received_at']
        event['spending_category']=meta['category'] if event['kind'] in ('purchase','bill_payment') else None
        event['category_label_status']=meta['category_status'] if event['kind'] in ('purchase','bill_payment') else 'not_applicable'
        pattern=CATALOG[scenario][1 if language=='ar' else 0][index]
        if '@status' in pattern:
            pattern=pattern.replace('@status','{event_status}')
            data['event_status']={'text':STATUS['ar' if language=='ar' else 'en'][event['status']],'value':event['status']}
        roles={field for _,field,_,_ in string.Formatter().parse(pattern) if field}
        expected[event['id']]=set(roles)
        if event['kind'] in FINANCIAL or event['kind']=='unknown':
            expected[event['id']].update(['transaction_amount','transaction_currency','transaction_date','transaction_time'])
            if event['kind'] in ('purchase','bill_payment','refund','reversal'):expected[event['id']].add('merchant')
        # Intentionally absent fields are not targets with hidden invented values.
        missing_candidates=[k for k in ('merchant','transaction_amount','transaction_currency') if k in roles]
        if rng.random()<.06 and scenario in ('purchase','transfer_out','bill_payment','unknown') and missing_candidates:
            missing=rng.choice(missing_candidates)
            data.pop(missing,None)
            if missing=='merchant':event['spending_category']=None;event['category_label_status']='not_observable'
            difficulty.append('missing_required_field')
        if event_index:builder.literal('\n---\n' if language!='ar' else '\nثم: ')
        event_start=len(builder.text)
        # Space noise only affects literal clauses, not spans or their boundaries.
        if rng.random()<.2:
            pattern=pattern.replace(' ',rng.choice(['  ','\u00a0','\n']))
            difficulty.append('spacing_noise')
        builder.render(pattern,data,event['id'])
        # FX information has distinct original/settled roles; no fake historical rates.
        if event['kind']=='purchase' and rng.random()<.18:
            original_currency=rng.choice(['USD','EUR','GBP'])
            original=Decimal(rng.randrange(1,100000))/100
            rate=Decimal({'USD':'3.6725','EUR':'4.10','GBP':'4.70'}[original_currency])
            settled=(original*rate).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
            # Existing transaction fields are the settled value: keep all mentions consistent.
            # Add this stressor only when the displayed transaction currency already is AED.
            if 'transaction_amount' in data and 'transaction_currency' in data and data['transaction_currency']['value']=='AED':
                settled=Decimal(data['transaction_amount']['value'])
                original=(settled/rate).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
                # Explicit illustrative rate is rounded to reproduce the displayed amounts.
                if original>0:
                    rate=(settled/original).quantize(Decimal('.000001'),rounding=ROUND_HALF_UP)
                    a,n=cash(original,original_currency,language,rng)
                    fx={'original_amount':{'text':surface(a,language,rng),'value':n},
                        'original_currency':{'text':original_currency,'value':original_currency},
                        'fx_rate':{'text':str(rate),'value':str(rate)}}
                    builder.literal(' Original / الأصل: ')
                    builder.render('{original_currency} {original_amount}; FX {fx_rate}.',fx,event['id'])
                    expected[event['id']].update(fx)
                    difficulty.append('multiple_currency_roles')
        events.append(event);sources.append(meta)
        ranges.append({'event_id':event['id'],'start':event_start,'end':len(builder.text)})
        used.append(family_id(scenario,language,index))
    # Drop only at a span boundary. Deleted fields become null; no partial entity targets.
    if len(events)==1 and rng.random()<.07 and len(builder.spans)>3:
        cut=rng.choice(builder.spans[2:])['start']
        builder.text=builder.text[:cut].rstrip()+'…'
        builder.spans=[s for s in builder.spans if s['end']<=cut]
        difficulty.append('truncated')
    finalize(builder,events,expected)
    for scope in ranges:
        scope['end']=min(scope['end'],len(builder.text))
        scope['start_utf16']=utf16_offset(builder.text,scope['start'])
        scope['end_utf16']=utf16_offset(builder.text,scope['end'])
    for event in events:
        if event['fields'].get('merchant') is None and event['kind'] in ('purchase','bill_payment'):
            event['spending_category']=None;event['category_label_status']='not_observable'
        if event['kind'] in ('purchase','bill_payment') and event['status']!='posted':
            event['spending_category']=None;event['category_label_status']='not_settled'
    row={'id':f'sms-v2-{seed}-{sequence:06}','schema_version':VERSION,'split':split,'language':language,
         'text':builder.text,'received_at':received,'sender_hint':'SYNTHETIC-SCENARIO',
         'message_type':'multi_event' if len(events)>1 else events[0]['kind'],
         'events':events,'event_ranges':ranges,'entities':builder.spans,'family_ids':used,'difficulty':sorted(set(difficulty)),
         'needs_review':any(e['ledger_action']=='review' for e in events),
         'provenance':{'private_data_used':False,'format_status':'independently_authored_illustrative',
                       'generator_version':VERSION,'seed':seed,'merchant_sources':sources}}
    validate(row)
    return row

class JsonGzip:
    def __init__(self,path):
        self.raw=path.open('wb');self.stream=gzip.GzipFile(filename='',mode='wb',fileobj=self.raw,mtime=0)
    def write(self,row):self.stream.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
    def close(self):self.stream.close();self.raw.close()

def generate(rows=24000,seed=20261129,output=None,verbose=True):
    output=Path(output or HERE/'release').resolve();output.mkdir(parents=True,exist_ok=True)
    rng=random.Random(seed);merchants,gaz_hash=public_merchants()
    writers={s:JsonGzip(output/f'{s}.jsonl.gz') for s in SPLITS}
    ner={s:JsonGzip(output/f'{s}.bio.jsonl.gz') for s in SPLITS}
    counts={name:Counter() for name in ['splits','types','languages','statuses','actions','difficulty']}
    groups={s:set() for s in SPLITS};brands={s:set() for s in SPLITS};texts=set();previews=[];ignored=0
    with (output/'messages.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        fields=['id','split','language','message_type','text','event_count','event_kinds','directions','statuses','amounts','currencies',
                'merchants','counterparties','transaction_dates','transaction_times','balances','balance_currencies','fees','fee_currencies',
                'original_amounts','original_currencies','requested_amounts','requested_currencies','due_amounts','due_currencies','due_dates',
                'card_last4','account_last4','references','needs_review','family_ids']
        csvout=csv.DictWriter(stream,fieldnames=fields);csvout.writeheader()
        for sequence in range(rows):
            split='train' if sequence<int(rows*2/3) else 'validation' if sequence<int(rows*5/6) else 'challenge'
            row=build_row(sequence,split,rng,merchants,seed)
            # Avoid duplicated text across the entire release, including notices without slots.
            if row['text'] in texts:
                # A unique non-semantic transport reference is explicitly outside extraction targets.
                row['text']+=f' [msgid {sequence:06}]'
                row['difficulty']=sorted(set(row['difficulty']+['transport_marker']))
            texts.add(row['text'])
            validate(row)
            token_rows=bio(row);ignored+=sum(t['label']=='IGNORE' for t in token_rows)
            writers[split].write(row);ner[split].write({'id':row['id'],'tokens':token_rows})
            groups[split].update(row['family_ids'])
            for event,source in zip(row['events'],row['provenance']['merchant_sources']):
                if source['merchant_identity'] and event['fields'].get('merchant'):
                    brands[split].add(source['merchant_identity'].casefold())
            counts['splits'][split]+=1;counts['types'][row['message_type']]+=1;counts['languages'][row['language']]+=1
            for e in row['events']:
                counts['statuses'][e['status']]+=1;counts['actions'][e['ledger_action']]+=1
            counts['difficulty'].update(row['difficulty'])
            scalar=lambda name:' | '.join(str(e['fields'].get(name) or '') for e in row['events'])
            csvout.writerow({'id':row['id'],'split':split,'language':row['language'],'message_type':row['message_type'],'text':row['text'],
                'event_count':len(row['events']),'event_kinds':' | '.join(e['kind'] for e in row['events']),
                'directions':' | '.join(e['direction'] for e in row['events']),'statuses':' | '.join(e['status'] for e in row['events']),
                'amounts':scalar('transaction_amount'),'currencies':scalar('transaction_currency'),'merchants':scalar('merchant'),
                'counterparties':scalar('counterparty'),'transaction_dates':scalar('transaction_date'),'transaction_times':scalar('transaction_time'),
                'balances':scalar('balance_amount'),'balance_currencies':scalar('balance_currency'),'fees':scalar('fee_amount'),'fee_currencies':scalar('fee_currency'),
                'original_amounts':scalar('original_amount'),'original_currencies':scalar('original_currency'),
                'requested_amounts':scalar('requested_amount'),'requested_currencies':scalar('requested_currency'),
                'due_amounts':scalar('due_amount'),'due_currencies':scalar('due_currency'),'due_dates':scalar('due_date'),
                'card_last4':scalar('card_last4'),'account_last4':scalar('account_last4'),'references':scalar('reference'),
                'needs_review':row['needs_review'],'family_ids':' | '.join(row['family_ids'])})
            if len(previews)<18 or (split!='train' and sum(x['split']==split for x in previews)<6):previews.append(row)
    for writer in list(writers.values())+list(ner.values()):writer.close()
    for a,b in [('train','validation'),('train','challenge'),('validation','challenge')]:
        assert not groups[a]&groups[b]
        assert not brands[a]&brands[b]
    assert ignored==0,f'{ignored} BIO tokens cross entity boundaries'
    (output/'preview.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in previews),encoding='utf-8')
    from fixtures import cases
    edge=cases()
    (output/'edge_cases.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in edge),encoding='utf-8')
    manifest={'schema_version':VERSION,'seed':seed,'row_count':rows,'counts':{k:dict(v) for k,v in counts.items()},
              'format_families_total':len(CATALOG)*8,'families_per_split':{s:sorted(groups[s]) for s in SPLITS},
              'merchant_counts_per_split':{s:len(brands[s]) for s in SPLITS},'family_overlap':0,'merchant_overlap':0,
              'bio_ignored_tokens':ignored,'private_data_used':False,'gazetteer_sha256':gaz_hash,'adversarial_fixture_count':len(edge),
              'format_origin':'Project-authored illustrative formats; never authenticated bank wording.',
              'sources':[{'url':'https://www.wikidata.org/wiki/Wikidata:Licensing','license':'CC0-1.0','use':'structured business facts only'},
                         {'source':'synth/gazetteer/merchants.csv','use':'per-row approved public identity facts; no private inputs'}],
              'files':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in output.iterdir()
                       if p.name in {'messages.csv','preview.jsonl','edge_cases.jsonl'}|{f'{s}{suffix}' for s in SPLITS for suffix in ('.jsonl.gz','.bio.jsonl.gz')}}}
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    if verbose:print(json.dumps({'rows':rows,'counts':manifest['counts'],'families':manifest['format_families_total'],'family_overlap':0,'merchant_overlap':0,'bio_ignored_tokens':ignored},ensure_ascii=False,indent=2))
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows',type=int,default=24000)
    parser.add_argument('--seed',type=int,default=20261129)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.rows<600:parser.error('Use at least 600 rows to cover the ontology')
    generate(args.rows,args.seed,args.output)
