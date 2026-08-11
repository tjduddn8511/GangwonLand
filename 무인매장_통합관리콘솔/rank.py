# -*- coding: utf-8 -*-
import csv, glob, os, json
from collections import defaultdict
DIR=r"C:\Users\t0109\OneDrive\Desktop\강원랜드"
def find(kw):
    for p in glob.glob(os.path.join(DIR,"*.csv")):
        if kw in os.path.basename(p): return p
def rows(path):
    with open(path,encoding="cp949",newline="") as f:
        r=csv.reader(f); next(r)
        for row in r:
            if row: yield row

def rank(path,prod_i,qty_i,amt_i,filt=None,topn=30):
    q=defaultdict(float); a=defaultdict(float); days=defaultdict(set)
    for r in rows(path):
        if filt and not filt(r): continue
        p=r[prod_i].strip()
        try: qty=float(r[qty_i]) if qty_i is not None else 0
        except: qty=0
        try: amt=float(r[amt_i]) if amt_i is not None else 0
        except: amt=0
        q[p]+=qty; a[p]+=amt
    use_amt = amt_i is not None and sum(a.values())>0
    key=a if use_amt else q
    tot=sum(key.values())
    items=sorted(key.items(),key=lambda x:-x[1])
    out=[]
    for i,(p,v) in enumerate(items[:topn]):
        out.append([i+1,p,round(v),round(v/tot*100,1) if tot else 0, round(q[p]) if use_amt else None])
    return dict(n=len(key),total=round(tot),unit="원" if use_amt else "수량",rows=out)

res={}
res["minibar"]=rank(find("미니바"),2,3,4)
res["room"]=rank(find("룸서비스"),2,5,None)
res["robot"]=rank(find("커피로봇"),3,4,5)
with open(os.path.join(os.path.dirname(__file__),"rank_data.json"),"w",encoding="utf-8") as f:
    json.dump(res,f,ensure_ascii=False)
for k,v in res.items():
    print(k,"| 상품수",v["n"],"| 총",v["total"],v["unit"],"| top3:",[r[1] for r in v["rows"][:3]])
