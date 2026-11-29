"""Write the portable JSON Schema contract for Android/browser implementations."""
import json
from pathlib import Path
from schema import VERSION,KINDS,ROLES
HERE=Path(__file__).resolve().parent

def write_schema():
    statuses=['posted','pending','declined','reversed','scheduled','requested','not_applicable','unknown']
    schema={'$schema':'https://json-schema.org/draft/2020-12/schema','$id':'urn:ledger:sms-event:2.0.0',
      'title':'Ledger evidence-grounded SMS example','type':'object',
      'required':['id','schema_version','split','language','text','events','event_ranges','entities','family_ids','provenance'],
      'properties':{'id':{'type':'string'},'schema_version':{'const':VERSION},'split':{'enum':['train','validation','challenge']},
        'language':{'enum':['en','ar','mixed','other']},'text':{'type':'string','minLength':1},
        'received_at':{'type':'string','format':'date-time'},'sender_hint':{'type':'string'},
        'message_type':{'enum':list(KINDS)+['multi_event']},'events':{'type':'array','minItems':1,'items':{'$ref':'#/$defs/event'}},
        'entities':{'type':'array','items':{'$ref':'#/$defs/span'}},'family_ids':{'type':'array','items':{'type':'string'}},
        'event_ranges':{'type':'array','items':{'type':'object','required':['event_id','start','end','start_utf16','end_utf16'],
             'properties':{'event_id':{'type':'string'},**{k:{'type':'integer','minimum':0} for k in ['start','end','start_utf16','end_utf16']}}}},
        'difficulty':{'type':'array','items':{'type':'string'}},'needs_review':{'type':'boolean'},
        'annotation_notes':{'type':'string'},'provenance':{'type':'object','required':['private_data_used','format_status'],
             'properties':{'private_data_used':{'const':False},'format_status':{'const':'independently_authored_illustrative'}}}},
      '$defs':{'event':{'type':'object','required':['id','kind','direction','status','fields','evidence','missing_fields','ledger_action','ledger_effect'],
        'properties':{'id':{'type':'string'},'kind':{'enum':list(KINDS)},'direction':{'enum':['in','out','internal','unknown','none']},
          'status':{'enum':statuses},'fields':{'type':'object','additionalProperties':False,'properties':{role:{'type':['string','null']} for role in ROLES}},
          'evidence':{'type':'object','propertyNames':{'enum':list(ROLES)},'additionalProperties':{'type':'array','items':{'type':'string'}}},
          'missing_fields':{'type':'array','items':{'enum':list(ROLES)}},'ledger_action':{'enum':['record','ignore','review']},
          'ledger_effect':{'enum':['expense','transfer','cash_movement','income','refund','reversal','none','unknown']},
          'review_reasons':{'type':'array','items':{'type':'string'}},'spending_category':{'type':['string','null']},'category_label_status':{'type':'string'}}},
       'span':{'type':'object','required':['id','event_id','role','start','end','start_utf16','end_utf16','text','value'],
        'properties':{'id':{'type':'string'},'event_id':{'type':'string'},'role':{'enum':list(ROLES)},
          **{key:{'type':'integer','minimum':0} for key in ['start','end','start_utf16','end_utf16']},'text':{'type':'string','minLength':1},'value':{'type':'string'}}}}}
    (HERE/'schema.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2),encoding='utf-8')
    return schema

if __name__=='__main__':write_schema()
