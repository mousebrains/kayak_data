import json, statistics as S, math, sys
def load(s):
    d=json.load(open(f'dv/{s}.json'))['value']['timeSeries'][0]['values'][0]['value']
    return {v['dateTime'][:10]:float(v['value']) for v in d if float(v['value'])>=0}
D,W,M=load('14307580'),load('14307605'),load('14307620')
print('Deadwood',len(D),min(D),max(D)); print('Swisshome',len(W),min(W),max(W)); print('Mapleton',len(M),min(M),max(M))
def ratios(L):
    return [(L[k]/M[k],M[k],k) for k in L if k in M and M[k]>0]
for name,L in [('Deadwood',D),('Swisshome',W)]:
    r=ratios(L); vals=[x[0] for x in r]
    print(name,'n',len(r),'median',round(S.median(vals),3),'mean',round(S.mean(vals),3))
    # by Mapleton flow class
    for lo,hi in [(0,500),(500,1500),(1500,5000),(5000,1e9)]:
        v=[x[0] for x in r if lo<=x[1]<hi]
        if v: print('  M %s-%s n=%d median %.3f'%(lo,hi,len(v),S.median(v)))
    # by season
    for lab,ms in [('Nov-Apr',{11,12,1,2,3,4}),('May-Oct',{5,6,7,8,9,10})]:
        v=[x[0] for x in r if int(x[2][5:7]) in ms]; print('  %s median %.3f'%(lab,S.median(v)))
# volume ratio
for name,L in [('Deadwood',D),('Swisshome',W)]:
    ks=[k for k in L if k in M]; print(name,'volume ratio',round(sum(L[k] for k in ks)/sum(M[k] for k in ks),3))
