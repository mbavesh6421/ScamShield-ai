import joblib, random, pandas as pd
from sklearn.model_selection import train_test_split
from model import load, build, metrics, obfuscate
from india import generate
df = load(); Xtr, Xte, ytr, yte = train_test_split(df.text, df.y, test_size=.2, stratify=df.y, random_state=42)
ind = generate(); itr, ite = ind[ind.split=='train'], ind[ind.split=='test']
r = random.Random(3); ite_obf = ite.text.where(ite.y==0, ite.text.map(lambda t: obfuscate(t, r, .9)))
base = build('lr', True).fit(Xtr, ytr)
aug = build('lr', True).fit(pd.concat([Xtr, itr.text]), pd.concat([ytr, itr.y]))
rows = []
for name, m in [("UCI only", base), ("UCI + Indian data", aug)]:
    for tn, X, y in [("UCI test (clean)", Xte, yte), ("Indian unseen templates", ite.text, ite.y), ("Indian unseen + obfuscated", ite_obf, ite.y)]:
        rows.append(dict(model=name, test=tn, **metrics(y, m.predict(X))))
res = pd.DataFrame(rows); res.to_csv('results_india.csv', index=False); print(res.round(3).to_string(index=False))
full = pd.concat([df[['text','y']], ind[['text','y']]])
joblib.dump(build('lr', True).fit(full.text, full.y), 'scamshield.joblib'); print('final model saved, n =', len(full))
