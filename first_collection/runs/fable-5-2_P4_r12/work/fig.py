import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
T=np.load('triples.npy'); N=5; h=np.sqrt(3)/2
rng=np.random.default_rng(0); a=rng.normal(size=N); b=rng.normal(size=N)
fig,ax=plt.subplots(1,2,figsize=(13,5.6),gridspec_kw={'width_ratios':[1.25,1]})
A=ax[0]; cm=plt.cm.viridis(np.linspace(0.05,0.95,N))
ys=np.array([-1.2*h,5.2*h])
for i in range(N):
    A.plot(i-ys/(2*h),ys,color='#e8556d',lw=1.5,alpha=.6); A.text(i-ys[1]/(2*h)-.1,ys[1]+.12,f'$V_{{a{i}}}$',color='#c2334c',ha='center',fontsize=11)
for j in range(N):
    A.plot([-3,5.6],[j*h,j*h],color='#d4b106',lw=1.5,alpha=.7); A.text(5.7,j*h,f'$V_{{b{j}}}$',color='#9a7d00',va='center',fontsize=11)
for k in range(N):
    A.plot(k-2+ys/(2*h),ys,color=cm[k],lw=2.6,alpha=.85); A.text(k-2+ys[0]/(2*h)-.1,ys[0]-.3,f'$I_{{c{k}}}$',color=cm[k],ha='center',fontsize=11)
for i,j,k,x,y in T:
    A.plot(x,y,'o',ms=15,color=cm[int(k)],mec='k',zorder=5); A.text(x,y,f'{int(i)}{int(j)}',ha='center',va='center',fontsize=7.5,color='w',zorder=6,fontweight='bold')
for i in range(N):
    for j in range(N):
        if abs(i-j)>2: A.plot(i-j/2,j*h,'o',ms=9,mfc='none',mec='gray',zorder=4)
A.set_aspect('equal'); A.axis('off')
A.set_title('Triple points $R_{ij}$, coloured by the c-line they sit on\n$k = i - j + 2$  (open circles: a–b crossings with no c-line)',fontsize=11)
B=ax[1]; c=np.zeros(N)
for i,j,k,x,y in T: c[int(k)]+=a[int(i)]*b[int(j)]
full=np.correlate(a,b,'full'); lags=np.arange(-(N-1),N)
B.bar(lags,full,color='lightgray',label='np.correlate(a, b), all 9 lags')
B.bar(np.arange(-2,3),c,width=.45,color=cm,edgecolor='k',label='tri-grid c-line sums (5 lines)')
B.axhline(0,color='k',lw=.6); B.set_xlabel('lag  $i-j$   (= $k-2$)'); B.set_ylabel('output'); B.legend(fontsize=9,loc='lower left')
B.set_title('If each node multiplies its a and b signals,\nthe c-lines read out the cross-correlation',fontsize=11)
plt.tight_layout(); plt.savefig('trigrid_correlation.png',dpi=140)
