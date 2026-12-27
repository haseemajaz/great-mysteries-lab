import numpy as np, json, time
rng=np.random.default_rng(7)

def grokking(p=53, hidden=128, steps=3000, lr=0.01, wd=2.0, frac=0.4):
    pairs=np.array([(a,b,(a+b)%p) for a in range(p) for b in range(p)])
    idx=rng.permutation(len(pairs)); ntr=int(frac*len(pairs))
    tr,te=pairs[idx[:ntr]],pairs[idx[ntr:]]
    # Sparse one-hot: hidden preactivation = E[a]+E[p+b]+b1, E is W1 transposed rows
    E=rng.normal(0,0.1,(2*p,hidden)).astype(np.float64)
    b1=np.zeros(hidden); W2=rng.normal(0,np.sqrt(2/hidden),(hidden,p)); b2=np.zeros(p)
    params=[E,b1,W2,b2]
    m=[np.zeros_like(x) for x in params]; v=[np.zeros_like(x) for x in params]
    log=[]
    def evalset(d):
        H=np.maximum(E[d[:,0]]+E[p+d[:,1]]+b1,0); Z=H@W2+b2; y=d[:,2]
        acc=float((Z.argmax(1)==y).mean())
        z=Z-Z.max(1,keepdims=True)
        loss=float(-np.log(np.exp(z[np.arange(len(y)),y])/np.exp(z).sum(1)).mean())
        return acc,loss
    t0=time.time(); ytr=tr[:,2]
    for step in range(1,steps+1):
        Hpre=E[tr[:,0]]+E[p+tr[:,1]]+b1; H=np.maximum(Hpre,0); Z=H@W2+b2
        z=Z-Z.max(1,keepdims=True); P=np.exp(z); P/=P.sum(1,keepdims=True)
        dZ=P; dZ[np.arange(len(ytr)),ytr]-=1; dZ/=len(ytr)
        dW2=H.T@dZ; db2=dZ.sum(0); dH=(dZ@W2.T)*(Hpre>0)
        dE=np.zeros_like(E); np.add.at(dE,tr[:,0],dH); np.add.at(dE,p+tr[:,1],dH)
        grads=[dE,dH.sum(0),dW2,db2]
        for i in range(4):
            if i in (0,2): params[i]-=lr*wd*params[i]
            m[i]=0.9*m[i]+0.1*grads[i]; v[i]=0.999*v[i]+0.001*grads[i]**2
            params[i]-=lr*(m[i]/(1-0.9**step))/(np.sqrt(v[i]/(1-0.999**step))+1e-8)
        if step in (1,10,50,100,200,500,1000,1500,2000,2500,3000):
            a_tr,l_tr=evalset(tr); a_te,l_te=evalset(te)
            log.append(dict(step=step,train_acc=a_tr,train_loss=l_tr,test_acc=a_te,test_loss=l_te,
                            weight_norm=float(np.sqrt((E**2).sum()+(W2**2).sum()))))
            print(log[-1],flush=True)
    return dict(p=p,hidden=hidden,steps=steps,lr=lr,weight_decay=wd,train_fraction=frac,
                n_train=int(ntr),n_test=int(len(te)),seconds=time.time()-t0,log=log,
                note="AdamW, full batch, sparse one-hot embedding equivalent to dense MLP first layer")

def double_descent():
    rng2=np.random.default_rng(11); n,d=200,50
    X=rng2.normal(size=(n,d)); Xte=rng2.normal(size=(2000,d))
    w=rng2.normal(size=d)/np.sqrt(d)
    y=X@w+rng2.normal(0,0.5,n); yte=Xte@w
    widths=[10,25,50,100,150,180,200,220,300,500,1000,2000]
    out=[]
    for mwidth in widths:
        reps=[]
        for rep in range(5):
            r=np.random.default_rng(100+rep)
            A=r.normal(size=(d,mwidth))/np.sqrt(d)
            Phi=np.maximum(X@A,0); Phite=np.maximum(Xte@A,0)
            alpha=np.linalg.solve(Phi@Phi.T+1e-6*np.eye(n),y)
            pred=Phite@(Phi.T@alpha); ptr=Phi@(Phi.T@alpha)
            reps.append((float(np.mean((ptr-y)**2)),float(np.mean((pred-yte)**2))))
        out.append(dict(width=mwidth,train_mse=float(np.mean([a for a,b in reps])),
                        test_mse_clean=float(np.mean([b for a,b in reps])),
                        test_mse_sd=float(np.std([b for a,b in reps]))))
        print(out[-1],flush=True)
    return dict(n_train=n,input_dim=d,noise_sd=0.5,ridge_lambda=1e-6,reps=5,rows=out)

dd=double_descent(); json.dump(dict(double_descent=dd),open('results_partial.json','w'),indent=2)
res=dict(double_descent=dd,grokking=grokking())
with open('results.json','w') as f: json.dump(res,f,indent=2)
print('done')
