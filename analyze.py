"""Run from the repo root. SQL objects exist only for this connection."""
import hashlib, io, os, urllib.request, zipfile
from pathlib import Path
import pandas as pd
import pyodbc

source = Path('data.zip')
if not source.exists():
    urllib.request.urlretrieve('https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip',source)
assert hashlib.sha256(source.read_bytes()).hexdigest() == '56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602'
with zipfile.ZipFile(source) as z:
    raw = pd.read_excel(io.BytesIO(z.read('default of credit card clients.xls')),header=1)
df = raw[['ID','LIMIT_BAL','PAY_6','PAY_5','PAY_4','PAY_3','PAY_2','PAY_0','default payment next month']].copy()
df.columns = 'client_id credit_limit apr may_code jun jul aug sep outcome'.split()
assert len(df)==30000 and df.client_id.is_unique and not df.isna().any().any()
assert df.outcome.isin([0,1]).all() and df.credit_limit.gt(0).all()
history = df.iloc[:,2:8]
assert history.isin(range(-2,9)).all().all()
assert df.eq(df.astype('int64')).all().all()
conn = pyodbc.connect(os.getenv('CREDIT_SQL','Driver={ODBC Driver 18 for SQL Server};Server=localhost;Database=tempdb;Trusted_Connection=yes;TrustServerCertificate=yes'))
cur = conn.cursor()
cur.execute('CREATE TABLE #cards ('+', '.join(c+' int NOT NULL' for c in df.columns)+', PRIMARY KEY(client_id))')
# Batches keep each statement below SQL Server's parameter limit.
rows = list(df.itertuples(index=False,name=None))
for start in range(0,len(rows),200):
    batch = rows[start:start+200]
    cur.execute('INSERT INTO #cards VALUES '+','.join(['(?,?,?,?,?,?,?,?,?)']*len(batch)),[n for row in batch for n in row])
cur.execute(Path('portfolio.sql').read_text(encoding='utf8'))
result = pd.DataFrame.from_records(cur.fetchall(),columns=[x[0] for x in cur.description])
conn.close()

# Independent classification and sums in pandas
df['flagged_ntd'] = df.credit_limit * df.outcome
cuts = {
    'Status':pd.cut(df.sep,[-3,0,1,9],labels=['1 | Code <= 0','2 | Code 1','3 | Code 2+']),
    'Transition':(df.aug.ge(2).astype(int)+2*df.sep.ge(2)).map(dict(enumerate(
        ['1 | Neither month','2 | August only','3 | September only','4 | Both months']))),
    'Frequency':history.ge(2).sum(axis=1).astype(str)+' months'
}
Path('outputs').mkdir(exist_ok=True)
for name,labels in cuts.items():
    check = df.groupby(labels,observed=True).agg(clients=('client_id','size'),defaults=('outcome','sum'),
        limits_ntd=('credit_limit','sum'),flagged_ntd=('flagged_ntd','sum')).sort_index()
    out = result[result.dimension==name].drop(columns='dimension').set_index('segment').sort_index()
    assert list(out.index)==list(check.index) and out[check.columns].values.tolist()==check.values.tolist()
    assert out.clients.sum()==30000 and out.defaults.sum()==6636 and out.portfolio_defaults.eq(6636).all()
    out = out.drop(columns='portfolio_defaults')
    out.to_csv('outputs/'+name+'.csv')
    print(name, out.assign(rate=(100*out.defaults/out.clients).round(2),share=(100*out.defaults/6636).round(2)))
print('All bands reconciled.')
