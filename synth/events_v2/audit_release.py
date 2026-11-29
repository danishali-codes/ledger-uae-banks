"""Audit the public v2 release without opening any private-data directory."""
import csv
import argparse
import gzip
import hashlib
import json
import subprocess
from pathlib import Path
from schema import validate,bio,KINDS
HERE=Path(__file__).resolve().parent

def audit(git_ref=None):
    release=HERE/'release';manifest=json.loads((release/'manifest.json').read_text(encoding='utf-8'))
    groups={};merchants={};ids=set();texts=set();text_by_id={};count=0;all_types=set();entity_total=0
    for name,meta in manifest['files'].items():
        path=release/name
        assert path.stat().st_size==meta['bytes']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256'],name
        if git_ref:
            prefix=':' if git_ref=='index' else git_ref+':'
            blob=subprocess.check_output(['git','show',prefix+'synth/events_v2/release/'+name],cwd=HERE.parents[1])
            assert hashlib.sha256(blob).hexdigest()==meta['sha256'],'Git normalization changed release bytes: '+name
    for split in ('train','validation','challenge'):
        groups[split]=set();merchants[split]=set();split_count=0
        with gzip.open(release/f'{split}.jsonl.gz','rt',encoding='utf-8') as source,gzip.open(release/f'{split}.bio.jsonl.gz','rt',encoding='utf-8') as tagged:
            for line in source:
                row=json.loads(line);token_row=json.loads(next(tagged))
                validate(row)
                assert row['id'] not in ids and row['text'] not in texts
                ids.add(row['id']);texts.add(row['text']);text_by_id[row['id']]=row['text']
                assert row['split']==split
                assert token_row['id']==row['id'] and token_row['tokens']==bio(row)
                assert all(t['label']!='IGNORE' for t in token_row['tokens'])
                all_types.update(e['kind'] for e in row['events']);entity_total+=len(row['entities'])
                groups[split].update(row['family_ids'])
                for event,meta in zip(row['events'],row['provenance']['merchant_sources']):
                    if meta['merchant_identity'] and event['fields'].get('merchant'):
                        merchants[split].add(meta['merchant_identity'].casefold())
                split_count+=1;count+=1
            assert next(tagged,None) is None
        assert split_count==manifest['counts']['splits'][split]
    for a,b in [('train','validation'),('train','challenge'),('validation','challenge')]:
        assert not groups[a]&groups[b]
        assert not merchants[a]&merchants[b]
    assert count==manifest['row_count']
    assert set(KINDS)==all_types
    with (release/'messages.csv').open(encoding='utf-8-sig',newline='') as source:
        flat=list(csv.DictReader(source))
        assert len(flat)==count and {r['id'] for r in flat}==ids
        assert all(r['text']==text_by_id[r['id']] for r in flat)
    edges=[json.loads(x) for x in (release/'edge_cases.jsonl').read_text(encoding='utf-8').splitlines()]
    for row in edges:validate(row)
    # Validate the declarative contract as well when the standard project environment has jsonschema.
    try:
        import jsonschema
        schema=json.loads((HERE/'schema.json').read_text(encoding='utf-8'))
        for row in edges:jsonschema.validate(row,schema)
        schema_check=True
    except ImportError:schema_check='optional jsonschema package unavailable; procedural validation passed'
    result={'rows_validated':count,'entities_validated':entity_total,'fixture_count':len(edges),'all_event_types_present':True,
            'hashes_match':True,'family_overlap':0,'merchant_overlap':0,'bio_alignment_errors':0,'json_schema_check':schema_check,
            'private_data_opened':False,'limits':'Structural/normalization tests and authored targets do not establish real-world model accuracy or native Arabic quality.'}
    if git_ref:result['git_release_bytes_match']=True
    (HERE/'audit_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--git-ref')
    args=parser.parse_args();audit(args.git_ref)
