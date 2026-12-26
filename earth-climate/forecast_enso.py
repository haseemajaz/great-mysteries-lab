import csv, json, math
rows=list(csv.DictReader(open('oni_seasons.csv')))
dates=[r['centre_month'][:7] for r in rows]
y=[float(r['oni']) for r in rows]
months=[int(d[5:7]) for d in dates]
# fixed origins: monthly, origin index from 2000-01, target within series
start=dates.index('2000-01')
def corr(a,b):
    ma=sum(a)/len(a); mb=sum(b)/len(b)
    num=sum((x-ma)*(z-mb) for x,z in zip(a,b))
    den=math.sqrt(sum((x-ma)**2 for x in a)*sum((z-mb)**2 for z in b))
    return num/den if den else float('nan')
def mae(a,b): return sum(abs(x-z) for x,z in zip(a,b))/len(a)
out={}
for lead in range(1,13):
    obs=[]; pers=[]; clim=[]; ar=[]
    for i in range(start,len(y)-lead):
        t=i+lead
        obs.append(y[t]); pers.append(y[i])
        past=[y[j] for j in range(i+1) if months[j]==months[t]]
        clim.append(sum(past)/len(past))
        # AR(1) direct lead regression fitted on pairs fully before origin
        xs=[y[j] for j in range(i-lead+1)]; ys=[y[j+lead] for j in range(i-lead+1)]
        mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
        slope=sum((a-mx)*(b-my) for a,b in zip(xs,ys))/sum((a-mx)**2 for a in xs)
        ar.append(my+slope*(y[i]-mx))
    out[lead]={'n':len(obs),
      'persistence':{'acc':round(corr(pers,obs),4),'mae':round(mae(pers,obs),4)},
      'climatology':{'acc':round(corr(clim,obs),4),'mae':round(mae(clim,obs),4)},
      'ar1_direct':{'acc':round(corr(ar,obs),4),'mae':round(mae(ar,obs),4)}}
    print(lead,out[lead])
json.dump({'series':'NOAA ONI via datasets/el-nino-oni seasons.csv','rows':len(y),
 'range':[dates[0],dates[-1]],'origins_from':'2000-01','leads':out},
 open('enso_results.json','w'),indent=2)
