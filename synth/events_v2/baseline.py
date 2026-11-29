"""Synthetic-only type-classification sanity check; not real-world validation."""
from collections import Counter
import gzip
import json
import os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='4'
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import classification_report,confusion_matrix
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent

def read(split):
    with gzip.open(HERE/'release'/f'{split}.jsonl.gz','rt',encoding='utf-8') as source:return [json.loads(x) for x in source]

if __name__=='__main__':
    train=read('train')
    model=make_pipeline(HashingVectorizer(analyzer='char',ngram_range=(2,5),n_features=2**16,alternate_sign=False),
                        SGDClassifier(loss='log_loss',max_iter=60,tol=1e-3,random_state=902))
    with threadpool_limits(limits=4):model.fit([r['text'] for r in train],[r['message_type'] for r in train])
    labels=sorted({r['message_type'] for r in train})
    result={'purpose':'Synthetic-only sanity check. No real SMS evaluation, no NER model, no calibrated auto-accept claim.',
            'model':'character hashing 2–5 grams + SGD logistic classifier','train_rows':len(train),'input_fields':['text'],'results':{}}
    for split in ('validation','challenge'):
        rows=read(split);pred=model.predict([r['text'] for r in rows]);truth=[r['message_type'] for r in rows]
        result['results'][split]={'classification_report':classification_report(truth,pred,labels=labels,output_dict=True,zero_division=0),
                                  'confusion_matrix':confusion_matrix(truth,pred,labels=labels).tolist(),'class_order':labels}
        print(split,'synthetic macro-F1:',round(result['results'][split]['classification_report']['macro avg']['f1-score'],4))
    (HERE/'baseline_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
