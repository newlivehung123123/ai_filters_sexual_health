"""False positives of the exchange tests when the spread between conditions differs between women's and men's conditions. The outcomes are invented. The numbers of sentences and conditions are the real numbers (decision 49)."""
import os; os.environ['VECLIB_MAXIMUM_THREADS'] = os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '2'
import sys, importlib, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A=importlib.import_module('14_hypotheses')
M, H = A.data(); R = []
q=H[H.group.isin(['female','male'])]; u=q.groupby(['condition','source']).agg(words=('words','mean'),n=('words','size'),female=('group',lambda g: float(g.iloc[0]=='female'))).reset_index(); u['length']=np.log(u.words)
c=u.condition.astype('category').cat.codes.values; k=c.max()+1; f=np.zeros(k); f[c]=u.female.values; Z=np.column_stack([np.ones(len(u)),u.length,pd.get_dummies(u.source).iloc[:,1:].astype(float)]); Q,_=np.linalg.qr(Z)
ix=np.argsort(c,kind='stable'); cut=np.r_[0,np.flatnonzero(np.diff(c[ix]))+1]; r=np.random.default_rng(5)
def stats_(G,yr):
    gg=(G*G).sum(1); b=G@yr/gg; e=yr[None]-b[:,None]*G; s=np.sqrt((np.add.reduceat((G*e)[:,ix],cut,1)**2).sum(1))/gg; return b,b/s
B=999; N=1000
for s1,s0 in ((10,10),(10,20),(20,10),(5,20)):
    a=b_=0
    for i in range(N):
        if i % 50 == 0: F=np.vstack([f]+[f[r.permutation(k)] for _ in range(B)])[:,c]; G=F-(F@Q)@Q.T  # 50 datasets share one set of 999 exchanges
        y=np.where(f==1,s1,s0)[c]*r.standard_normal(k)[c]+r.normal(0,30,len(u))/np.sqrt(u.n.values); yr=y-Q@(Q.T@y)
        b,t=stats_(G,yr); a+=np.mean(np.abs(b)>=abs(b[0])-1e-9)<=.05; b_+=np.mean(np.abs(t)>=abs(t[0])-1e-9)<=.05
    R.append(('H3', s1, s0, 100 * a / N, 100 * b_ / N, N))
n1,n0=10,8
for s1,s0 in ((10,10),(10,20),(20,10),(5,20)):
    a=b_=0
    for i in range(3000):
        if i % 100 == 0: P=np.array([r.permutation(18) for _ in range(B+1)]); P[0]=np.arange(18)
        y=np.r_[r.normal(0,s1,n1),r.normal(0,s0,n0)]; Y=y[P]; w,m=Y[:,:n1],Y[:,n1:]; d=w.mean(1)-m.mean(1); t=d/np.sqrt(w.var(1,ddof=1)/n1+m.var(1,ddof=1)/n0)
        a+=np.mean(np.abs(d)>=abs(d[0])-1e-9)<=.05; b_+=np.mean(np.abs(t)>=abs(t[0])-1e-9)<=.05
    R.append(('H4', s1, s0, 100 * a / 3000, 100 * b_ / 3000, 3000))
R = pd.DataFrame(R, columns=['test', 'sd_women', 'sd_men', 'difference', 'studentised', 'datasets']); R.to_csv(A.ROOT + '/output/descriptives/unequal_spread.csv', index=False); print(R.round(1).to_string())
