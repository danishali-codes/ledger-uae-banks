"""Adversarial examples are project-authored, never private SMS samples."""
from generate import Builder, finalize
from schema import VERSION, validate

def case(identifier,kind,pattern,values,direction='none',status='not_applicable',notes='',review_reasons=None):
    event={'id':'e0','kind':kind,'direction':direction,'status':status,'fields':{},'evidence':{},'missing_fields':[],
           'spending_category':None,'category_label_status':'not_applicable','review_reasons':review_reasons or []}
    builder=Builder()
    fields={role:{'text':raw,'value':value} for role,(raw,value) in values.items()}
    builder.render(pattern,fields,'e0')
    expected={'e0':set(values)}
    if kind in ('purchase','transfer','unknown'):
        expected['e0'].update(['transaction_amount','transaction_currency','merchant','counterparty','transaction_date','transaction_time'])
    finalize(builder,[event],expected)
    row={'id':identifier,'schema_version':VERSION,'split':'challenge','language':'en','text':builder.text,
         'received_at':'2026-11-29T08:00:00+00:00','sender_hint':'SYNTHETIC-SCENARIO','message_type':kind,
         'events':[event],'entities':builder.spans,'family_ids':[identifier],'difficulty':['adversarial_fixture'],
         'event_ranges':[{'event_id':'e0','start':0,'end':len(builder.text),'start_utf16':0,'end_utf16':len(builder.text.encode('utf-16-le'))//2}],
         'needs_review':event['ledger_action']=='review','annotation_notes':notes,
         'provenance':{'private_data_used':False,'format_status':'independently_authored_illustrative','generator_version':VERSION}}
    if identifier=='edge.arabic_digits':row['language']='ar'
    if identifier=='edge.unsupported_language':row['language']='other'
    validate(row)
    return row

def cases():
    return [
      case('edge.otp_not_purchase','otp','OTP {otp_code} for {requested_currency} {requested_amount} at {merchant}. No debit receipt.',
           {'otp_code':('005901','005901'),'requested_currency':('AED','AED'),'requested_amount':('500.00','500.00'),'merchant':('SYNTH MART 123','SYNTH MART 123')},status='requested'),
      case('edge.counterparty_not_merchant','transfer','🔔 Sent {transaction_currency} {transaction_amount} to {counterparty}. Fee {fee_currency} {fee_amount}. Available {balance_currency} {balance_amount}. {event_status}.',
           {'transaction_currency':('AED','AED'),'transaction_amount':('500.00','500.00'),'counterparty':('SYNTH PERSON 88','SYNTH PERSON 88'),
            'fee_currency':('AED','AED'),'fee_amount':('2.00','2.00'),'balance_currency':('AED','AED'),'balance_amount':('500.00','500.00'),
            'event_status':('posted','posted')},direction='out',status='posted'),
      case('edge.declined_not_expense','purchase','Card purchase of {transaction_currency} {transaction_amount} at {merchant}: {event_status}. No funds moved.',
           {'transaction_currency':('AED','AED'),'transaction_amount':('80.00','80.00'),'merchant':('SYNTH CAFE','SYNTH CAFE'),'event_status':('declined','declined')},direction='out',status='declined'),
      case('edge.balance_not_amount','balance','Account available balance: {balance_currency} {balance_amount}.',
           {'balance_currency':('AED','AED'),'balance_amount':('1,200.50','1200.50')}),
      case('edge.ambiguous_debit','unknown','Account debited {transaction_currency} {transaction_amount}. Reference {reference}.',
           {'transaction_currency':('AED','AED'),'transaction_amount':('500.00','500.00'),'reference':('SYNREF8821','SYNREF8821')},direction='out',status='posted',notes='No evidence distinguishing purchase, transfer or bill. Review; do not guess a merchant.'),
      case('edge.ambiguous_date','purchase','Purchase {transaction_currency} {transaction_amount} at {merchant} on 03/04/2026. {event_status}.',
           {'transaction_currency':('AED','AED'),'transaction_amount':('25.00','25.00'),'merchant':('SYNTH SHOP','SYNTH SHOP'),'event_status':('posted','posted')},direction='out',status='posted',review_reasons=['ambiguous_date'],notes='03/04/2026 lacks a declared date convention. transaction_date=null; retain ambiguity for review, never learn an invented date.'),
      case('edge.arabic_digits','purchase','شراء {transaction_currency} {transaction_amount} لدى {merchant}؛ الرصيد {balance_currency} {balance_amount}؛ {event_status}.',
           {'transaction_currency':('AED','AED'),'transaction_amount':('١٬٢٣٤٫٥٠','1234.50'),'merchant':('متجر تجريبي','متجر تجريبي'),
            'balance_currency':('AED','AED'),'balance_amount':('٩٬٠٠٠٫٠٠','9000.00'),'event_status':('تم التنفيذ','posted')},direction='out',status='posted'),
      case('edge.three_decimal_currency','transfer','Transfer to {counterparty}: {transaction_currency}{transaction_amount}. {event_status}.',
           {'counterparty':('SYNTH BENEFICIARY','SYNTH BENEFICIARY'),'transaction_currency':('KWD','KWD'),'transaction_amount':('12.345','12.345'),'event_status':('posted','posted')},direction='out',status='posted'),
      case('edge.personal_request','personal','Could you send {requested_currency} {requested_amount} for dinner? Nothing has been transferred yet.',
           {'requested_currency':('AED','AED'),'requested_amount':('200.00','200.00')}),
      case('edge.unsupported_language','unknown','配達時間を変更してください。',{},notes='Uncovered language/domain: do not force a financial class.'),
      case('edge.truncated_amount','purchase','Purchase at {merchant}: {transaction_currency} 1,2…',{'merchant':('SYNTH SHOP','SYNTH SHOP'),'transaction_currency':('AED','AED')},direction='out',status='unknown',notes='Partial number and uncertain status; amount null but explicit currency retained. Review.'),
      case('edge.notice_not_transfer','security_alert','A transfer beneficiary was added. No funds transfer has been made.',{}),
      case('edge.zero_authorization','purchase','Card verification at {merchant}: {transaction_currency} {transaction_amount}; {event_status}.',
           {'merchant':('SYNTH STORE','SYNTH STORE'),'transaction_currency':('AED','AED'),'transaction_amount':('0.00','0.00'),'event_status':('pending authorization','pending')},direction='out',status='pending')
    ]
