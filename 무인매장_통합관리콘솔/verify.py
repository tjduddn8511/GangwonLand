# -*- coding: utf-8 -*-
# 독립 재계산: 화면 하드코딩값과 원본 CSV 재계산값을 대조
import csv, glob, os
from collections import defaultdict
from datetime import datetime
DIR=r"C:\Users\t0109\OneDrive\Desktop\강원랜드"
def find(kw):
    for p in glob.glob(os.path.join(DIR,"*.csv")):
        if kw in os.path.basename(p): return p
def read_all(path):
    with open(path,encoding="cp949",newline="") as f:
        data=list(csv.reader(f))
    return data[0], data[1:]

def check(label, path, prod_i, qty_i, amt_i):
    header, body = read_all(path)
    # 전체 파일 행수(빈 줄 제외)
    nonempty=[r for r in body if r]
    prods=set(); qsum=0.0; asum=0.0
    for r in nonempty:
        prods.add(r[prod_i].strip())
        try: qsum+=float(r[qty_i]) if qty_i is not None else 0
        except: pass
        if amt_i is not None:
            try: asum+=float(r[amt_i])
            except: pass
    print(f"[{label}]")
    print(f"  파일 총 데이터행(헤더제외): {len(body)}  / 비어있지않은행: {len(nonempty)}")
    print(f"  고유 상품수: {len(prods)}")
    if amt_i is not None: print(f"  매출합계(원): {int(asum):,}")
    print(f"  수량합계: {int(qsum):,}")
    return header

print("헤더 확인:")
print(" 미니바:", check("미니바", find("미니바"),2,3,4))
print(" 룸서비스:", check("룸서비스", find("룸서비스"),2,5,None))
print(" 로봇:", check("AI로봇", find("커피로봇"),3,4,5))

# 룸서비스 할인 Y/N 재계산
h,body=read_all(find("룸서비스"))
dc=defaultdict(lambda:[0,0.0])
for r in body:
    if not r: continue
    yn=r[4].strip()
    try:q=float(r[5])
    except:q=0
    if yn in("Y","N"):dc[yn][0]+=1;dc[yn][1]+=q
print("\n[룸서비스 할인] Y행:",dc["Y"][0],"평균",round(dc["Y"][1]/dc["Y"][0],2),
      "| N행:",dc["N"][0],"평균",round(dc["N"][1]/dc["N"][0],2))

# 미니바 요일별(주말 급증 검증)
h,body=read_all(find("미니바"))
wd=defaultdict(list); dcnt=0
WD=["월","화","수","목","금","토","일"]
day=defaultdict(float)
for r in body:
    if not r: continue
    d=r[1].strip()[:10]
    try: amt=float(r[4])
    except: amt=0
    day[d]+=amt
for d,v in day.items():
    try: wd[datetime.strptime(d,"%Y-%m-%d").weekday()].append(v)
    except: pass
import statistics
avg={WD[k]:round(statistics.mean(v)) for k,v in sorted(wd.items())}
wk=statistics.mean([statistics.mean(wd[k]) for k in range(5)])
we=statistics.mean([statistics.mean(wd[k]) for k in (5,6)])
print("\n[미니바 요일평균]",avg)
print(f"  평일평균 {int(wk):,} / 주말평균 {int(we):,} → 주말 +{round((we-wk)/wk*100)}%")
