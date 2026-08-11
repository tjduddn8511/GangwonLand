# -*- coding: utf-8 -*-
import csv, glob, os, json, statistics
from collections import defaultdict
from datetime import datetime

DIR = r"C:\Users\t0109\OneDrive\Desktop\강원랜드"
def find(kw):
    for p in glob.glob(os.path.join(DIR,"*.csv")):
        if kw in os.path.basename(p): return p
def rows(path):
    with open(path,encoding="cp949",newline="") as f:
        r=csv.reader(f); next(r)
        for row in r:
            if row: yield row
def cv(s):
    s=[x for x in s if x is not None]
    if len(s)<2: return 0.0
    m=statistics.mean(s)
    return statistics.pstdev(s)/m if m else 0.0
WD=["월","화","수","목","금","토","일"]

def channel(path,date_i,prod_i,qty_i,amt_i,filt=None):
    monthly=defaultdict(float); wd=defaultdict(list); daily=defaultdict(float)
    prod_qty=defaultdict(float); prod_amt=defaultdict(float); prod_days=defaultdict(set); days=set()
    use_amt=amt_i is not None
    for r in rows(path):
        if filt and not filt(r): continue
        d=r[date_i].strip()[:10]
        if len(d)<10 or not d[0].isdigit(): continue
        try: qty=float(r[qty_i]) if qty_i is not None else 0
        except: qty=0
        amt=0
        if use_amt:
            try: amt=float(r[amt_i])
            except: amt=0
        val=amt if use_amt else qty
        p=r[prod_i].strip()
        monthly[d[:7]]+=val; daily[d]+=val; days.add(d)
        prod_qty[p]+=qty if qty else val; prod_amt[p]+=amt
        prod_days[p].add(d)
        try: wd[datetime.strptime(d,"%Y-%m-%d").weekday()].append(val)
        except: pass
    ms=sorted(monthly); mvals=[round(monthly[m]) for m in ms]
    total=sum(daily.values())
    if len(ms)>=2:
        h=len(ms)//2
        s1=sum(monthly[m] for m in ms[:h]); s2=sum(monthly[m] for m in ms[h:])
        growth=round((s2-s1)/s1*100,1) if s1 else 0
    else: growth=None
    key=prod_amt if use_amt and sum(prod_amt.values())>0 else prod_qty
    top=sorted(key.items(),key=lambda x:-x[1])[:10]
    nprod=len(key)
    span=max(1,len(days))
    dead=[p for p in key if len(prod_days[p])/span<0.10]
    regs=[p for p in key if len(prod_days[p])/span>=0.5]
    stockout=[]
    for p in regs:
        miss=1-len(prod_days[p])/span
        if miss>0.15: stockout.append((p,round(miss*100,1)))
    stockout.sort(key=lambda x:-x[1])
    wdavg={WD[k]:round(statistics.mean(v)) for k,v in sorted(wd.items())}
    return dict(months=ms,mvals=mvals,total=round(total),growth=growth,
        unit="원" if use_amt else "수량",nprod=nprod,
        top=[(p,round(v)) for p,v in top],
        dead_ratio=round(len(dead)/nprod*100,1) if nprod else 0,
        dead_ex=[p for p in dead][:8],
        stockout=stockout[:8],cv=round(cv([daily[d] for d in sorted(days)]),3),
        wdavg=wdavg,days=span,first=min(days),last=max(days))

res={}
p=find("미니바")
res["minibar"]=channel(p,1,2,3,4)
p=find("커피로봇")
res["robot"]=channel(p,0,3,4,5)
p=find("룸서비스")
res["room"]=channel(p,0,2,5,None)

# 룸서비스 할인효과
p=find("룸서비스")
disc=defaultdict(lambda:[0,0.0])  # Y/N -> [rows, qtysum]
prod_dn=defaultdict(lambda:{"Y":[0,0.0],"N":[0,0.0]})
for r in rows(p):
    yn=r[4].strip();
    try: q=float(r[5])
    except: q=0
    if yn in ("Y","N"):
        disc[yn][0]+=1; disc[yn][1]+=q
        prod_dn[r[2].strip()][yn][0]+=1; prod_dn[r[2].strip()][yn][1]+=q
disc_summary={}
for yn in ("Y","N"):
    c,q=disc[yn]
    disc_summary[yn]=dict(rows=c,qty=round(q),avg=round(q/c,2) if c else 0)
# 상품별 할인 유무 평균 비교 (둘 다 있는 상품)
both=[]
for pr,d in prod_dn.items():
    if d["Y"][0]>=5 and d["N"][0]>=5:
        ay=d["Y"][1]/d["Y"][0]; an=d["N"][1]/d["N"][0]
        both.append((pr,round(ay,2),round(an,2),round((ay-an)/an*100,1) if an else 0))
both.sort(key=lambda x:-x[3])
res["discount"]=dict(summary=disc_summary,by_product=both[:6])

# POS 상품구성
p=find("POS 영업장 상품별")
cat=defaultdict(float); prod_ratio=[]
for r in rows(p):
    try: ratio=float(r[7].replace("%","").strip())
    except: ratio=0
    cat[r[4].strip()]+=ratio
    prod_ratio.append((r[1].strip(),r[2].strip(),ratio))
prod_ratio.sort(key=lambda x:-x[2])
res["pos"]=dict(cat=sorted([(k,round(v,1)) for k,v in cat.items()],key=lambda x:-x[1])[:6],
    top=[(s,pr,round(v,2)) for s,pr,v in prod_ratio[:10]],
    store_cnt=len(set(x[0] for x in prod_ratio)))

with open(os.path.join(os.path.dirname(__file__),"site_data.json"),"w",encoding="utf-8") as f:
    json.dump(res,f,ensure_ascii=False)
print("OK")
print(json.dumps({k:(v if not isinstance(v,dict) else {kk:(vv if not isinstance(vv,list) else f'[{len(vv)}]') for kk,vv in v.items()}) for k,v in res.items()},ensure_ascii=False,indent=1)[:1500])
