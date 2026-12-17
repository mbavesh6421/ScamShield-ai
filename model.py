import re, random, joblib, pandas as pd, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, make_union
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, accuracy_score
from normalizer import normalize

def load():
    df = pd.read_csv('data/sms.raw', sep='\t', header=None, names=['label', 'text']).dropna()
    df['y'] = (df.label == 'spam').astype(int)
    return df

LEET_OUT = {'o':'0','i':'1','e':'3','a':'4','s':'5','t':'7'}
def obfuscate(text, rng, p=0.5):
    """Simulate scammer evasion: leetspeak, symbol swaps, spaced letters."""
    out = []
    for w in text.split():
        r = rng.random()
        if len(w) > 3 and r < p * 0.6:
            w = ''.join(LEET_OUT.get(c.lower(), c) if rng.random() < .6 else c for c in w)
        elif len(w) > 3 and r < p:
            w = '.'.join(w) if rng.random() < .5 else w.replace('a', '@', 1)
        out.append(w)
    return ' '.join(out)

def build(kind, use_norm=True):
    pre = normalize if use_norm else str.lower
    feats = make_union(TfidfVectorizer(preprocessor=pre, ngram_range=(1, 2), min_df=1, sublinear_tf=True),
                       TfidfVectorizer(preprocessor=pre, analyzer='char_wb', ngram_range=(2, 4), sublinear_tf=True, min_df=2))
    clf = MultinomialNB(alpha=0.1) if kind == 'nb' else LogisticRegression(C=10, max_iter=2000, class_weight='balanced')
    return make_pipeline(feats, clf)

def metrics(y, p):
    pr, rc, f1, _ = precision_recall_fscore_support(y, p, average='binary', zero_division=0)
    return dict(acc=accuracy_score(y, p), precision=pr, recall=rc, f1=f1)

if __name__ == '__main__':
    df = load()
    Xtr, Xte, ytr, yte = train_test_split(df.text, df.y, test_size=.2, stratify=df.y, random_state=42)
    rng = random.Random(7)
    Xte_obf = Xte.where(yte == 0, Xte.map(lambda t: obfuscate(t, rng, .6)))  # obfuscate only spam
    rows = []
    for kind in ['nb', 'lr']:
        for use_norm in [False, True]:
            m = build(kind, use_norm).fit(Xtr, ytr)
            for name, X in [('clean', Xte), ('obfuscated', Xte_obf)]:
                r = metrics(yte, m.predict(X)); r.update(model=kind.upper(), normalizer=use_norm, test=name); rows.append(r)
    res = pd.DataFrame(rows)[['model','normalizer','test','acc','precision','recall','f1']]
    res.to_csv('results.csv', index=False)
    print(res.round(3).to_string(index=False))
    sweep = []
    ms = {n: build('lr', n).fit(Xtr, ytr) for n in [False, True]}
    for p in [0.0, 0.3, 0.6, 0.9, 1.0]:
        r = random.Random(7); X = Xte.where(yte == 0, Xte.map(lambda t: obfuscate(t, r, p)))
        sweep.append({'obfuscation': p, **{('with_normalizer' if n else 'raw'): metrics(yte, m.predict(X))['recall'] for n, m in ms.items()}})
    pd.DataFrame(sweep).to_csv('sweep.csv', index=False); print(pd.DataFrame(sweep).round(3).to_string(index=False))
    final = build('lr', True).fit(df.text, df.y)
    joblib.dump(final, 'scamshield.joblib')
    print('saved model; n =', len(df), 'spam rate =', round(df.y.mean(), 3))
