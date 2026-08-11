# -*- coding: utf-8 -*-
import json, os
def clamp(x,a=0,b=100): return max(a,min(b,x))

# raw metrics from compute.py output (hardcoded snapshot)
M = {
 "미니바-그랜드호텔": dict(total=1226087300, unit="원", growth=-10.4, cv=0.573, nprod=123, dead=61.0, stockout=13.8, overstock=61.0, cover=100, err=None),
 "미니바-팰리스호텔": dict(total=2024600, unit="원", growth=-61.2, cv=1.686, nprod=3, dead=66.7, stockout=2.8, overstock=66.7, cover=59, err=None),
 "AI커피로봇":       dict(total=49145085, unit="원", growth=-5.8, cv=0.624, nprod=2, dead=0.0, stockout=0.0, overstock=0.0, cover=13, err=None),
 "룸서비스(IRD)":    dict(total=68543, unit="수량", growth=-8.6, cv=0.375, nprod=190, dead=46.8, stockout=22.8, overstock=46.8, cover=100, err=None),
 "무인키오스크":      dict(total=80474, unit="건", growth=None, cv=0.188, nprod=0, dead=None, stockout=None, overstock=None, cover=None, err=2.39),
}
W = {"성장성":25,"판매안정성":25,"상품효율":20,"채널운영":15,"재고건전성(추정)":15}

def score_channel(m):
    s={}
    # 성장성
    s["성장성"] = 60 if m["growth"] is None else clamp(50 + m["growth"]*1.5)
    # 판매안정성
    s["판매안정성"] = clamp(100 - m["cv"]*80)
    # 상품효율 (사장상품 낮을수록↑); 상품 5종 미만은 평가부적합 → 중립 60
    s["상품효율"] = 60 if (m["nprod"] is None or m["nprod"]<5 or m["dead"] is None) else clamp(100 - m["dead"])
    # 채널운영 (가동률 or 오류율)
    if m["err"] is not None: s["채널운영"] = clamp(100 - m["err"]*4)
    elif m["cover"] is not None: s["채널운영"] = clamp(m["cover"])
    else: s["채널운영"]=60
    # 재고건전성(추정) = 품절/과잉 낮을수록↑
    if m["stockout"] is None: s["재고건전성(추정)"]=60
    else: s["재고건전성(추정)"] = clamp(0.5*(100-m["stockout"]*2)+0.5*(100-m["overstock"]))
    total=sum(s[k]*W[k] for k in W)/100
    return s, round(total,1)

def grade(t):
    return ("S","우수") if t>=85 else ("A","양호") if t>=75 else ("B","주의") if t>=65 else ("C","경고") if t>=55 else ("D","위험")

def action(name,m,s):
    a=[]
    if m["growth"] is not None and m["growth"]<-15: a.append("매출 급감 원인 진단")
    if m["cv"]>1.0: a.append("수요 편차 극심 → 발주 재설계")
    if m["dead"] is not None and m["dead"]>55: a.append(f"사장상품 {m['dead']:.0f}% 정리·교체")
    if m["stockout"] is not None and m["stockout"]>20: a.append("품절 추정 높음 → 보충주기 단축")
    if m["cover"] is not None and m["cover"]<40: a.append("가동/기록률 저조 → 운영점검")
    if m["err"] is not None and m["err"]>2: a.append(f"키오스크 오류율 {m['err']}% 저감")
    if not a: a.append("현 수준 유지·미세조정")
    return a

out=[]
for name,m in M.items():
    s,t=score_channel(m)
    g,label=grade(t)
    out.append(dict(name=name, unit=m["unit"], total=m["total"], sub=s, score=t, grade=g, label=label, act=action(name,m,s), raw=m))
out.sort(key=lambda x:-x["score"])
print(json.dumps(out,ensure_ascii=False,indent=2))
# save for HTML
with open(os.path.join(os.path.dirname(__file__),"scorecard.json"),"w",encoding="utf-8") as f:
    json.dump(dict(channels=out,weights=W),f,ensure_ascii=False,indent=2)
