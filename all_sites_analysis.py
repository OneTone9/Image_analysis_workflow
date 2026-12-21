"""Analyze the three manually annotated circular ROS survey plots."""
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import gaussian_kde
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R=3.
A=np.pi*R**2
RADII=np.arange(1,21)*.05
SEED=20261221
NSIM=999
ROOT=Path(__file__).resolve().parent

def extract(path):
    img=np.asarray(Image.open(path).convert("RGB"))
    r,g,b=img.transpose(2,0,1)
    st=np.ones((3,3),bool)
    red=ndimage.binary_closing(ndimage.binary_opening((r>180)&(g<100)&(b<100),structure=st),structure=st)
    y,x=np.nonzero(red)
    if not len(x): raise ValueError(f"No red circle: {path}")
    cx,cy=x.mean(),y.mean()
    rp=np.median(np.hypot(x-cx,y-cy))
    if rp<=0: raise ValueError("Invalid circle")
    scale=R/rp
    black=ndimage.binary_opening((r<80)&(g<80)&(b<80)&~red,structure=st)
    labels,n=ndimage.label(black)
    counts=np.bincount(labels.ravel())[1:]
    ids=np.flatnonzero(counts>=5)+1
    if not len(ids): raise ValueError("No annotated objects")
    y,x=np.asarray(ndimage.center_of_mass(black,labels,ids)).T
    keep=np.hypot(x-cx,y-cy)<=rp
    f=pd.DataFrame(dict(centroid_x_px=x[keep],centroid_y_px=y[keep],centroid_x_m=(x[keep]-cx)*scale,centroid_y_m=(y[keep]-cy)*scale,area_px=counts[ids-1][keep]))
    f["area_cm2"]=f.area_px*scale**2*1e4
    f.insert(0,"object_id",np.arange(1,len(f)+1))
    return f,img,(cx,cy,rp)

def ripley(p,corrected=True):
    n=len(p)
    d=np.sort(pdist(p))
    k=np.searchsorted(d,RADII,side="right")
    if corrected:
        q=d[d<=RADII[-1]]
        overlap=2*R**2*np.arccos(q/(2*R))-.5*q*np.sqrt(4*R**2-q*q)
        K=2*A*np.r_[0.,np.cumsum(A/overlap)][k]/(n*(n-1))
    else:
        K=2*A*k/(n*n)
    return np.sqrt(K/np.pi)

def csr(p):
    rng=np.random.default_rng(SEED)
    n=len(p)
    obs=ripley(p)
    sim=[]
    for _ in range(NSIM):
        angle=rng.uniform(0,2*np.pi,n)
        rad=R*np.sqrt(rng.random(n))
        sim.append(ripley(np.c_[rad*np.cos(angle),rad*np.sin(angle)]))
    sim=np.asarray(sim)
    score=np.mean((obs-RADII)**2)
    pval=(1+np.count_nonzero(np.mean((sim-RADII)**2,axis=1)>=score))/(NSIM+1)
    return pd.DataFrame(dict(radius_m=RADII,observed_L_m=obs,historical_uncorrected_L_m=ripley(p,False),csr_theoretical_m=RADII,csr_lower_pointwise_m=np.quantile(sim,.025,axis=0),csr_upper_pointwise_m=np.quantile(sim,.975,axis=0))),pval

def save(fig,path):
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"),dpi=600,bbox_inches="tight")
    plt.close(fig)

def analyze(site):
    f,img,(cx,cy,rp)=extract(ROOT/"Data samples"/f"{site}_3m_areas.jpg")
    out=ROOT/"results"/site
    out.mkdir(parents=True,exist_ok=True)
    p=f[["centroid_x_m","centroid_y_m"]].to_numpy()
    a=f.area_cm2.to_numpy()
    if len(p)<3: raise ValueError("At least three features required")
    d=squareform(pdist(p))
    np.fill_diagonal(d,np.inf)
    nn=d.min(axis=1)
    L,pval=csr(p)
    s=dict(site=site,n=len(a),survey_area_m2=A,feature_density_m2=len(a)/A,area_min_cm2=a.min(),area_max_cm2=a.max(),area_mean_cm2=a.mean(),area_median_cm2=np.median(a),area_sd_cm2=a.std(ddof=1),total_area_cm2=a.sum(),coverage_percent=a.sum()/1e4/A*100,nn_mean_cm=nn.mean()*100,nn_sd_cm=nn.std(ddof=1)*100,csr_global_p=pval)
    f.to_csv(out/"features.csv",index=False)
    pd.DataFrame([s]).to_csv(out/"summary.csv",index=False)
    pd.DataFrame(dict(nearest_neighbour_distance_m=nn)).to_csv(out/"nearest_neighbour.csv",index=False)
    L.to_csv(out/"ripley_L.csv",index=False)
    fig,ax=plt.subplots(figsize=(6,6))
    ax.imshow(img)
    ax.scatter(f.centroid_x_px,f.centroid_y_px,s=7,c="red")
    ax.add_patch(plt.Circle((cx,cy),rp,fill=False,color="blue"))
    ax.axis("off")
    save(fig,out/"detection_check")
    fig,ax=plt.subplots(figsize=(5,4))
    ax.hist(a,bins=15,edgecolor="black")
    ax.set(xlabel="Funnel area (cm²)",ylabel="Count",title=site.capitalize())
    save(fig,out/"area_histogram")
    grid=np.linspace(-R,R,151)
    xx,yy=np.meshgrid(grid,grid)
    mask=xx**2+yy**2<=R**2
    z=np.full(xx.shape,np.nan)
    z[mask]=gaussian_kde(p.T,bw_method=.15)(np.vstack([xx[mask],yy[mask]]))*len(p)
    fig,ax=plt.subplots(figsize=(5,4.7))
    im=ax.pcolormesh(xx,yy,z,shading="auto",cmap="viridis")
    ax.scatter(*p.T,s=6,c="white",edgecolors="black",linewidths=.2)
    ax.set(xlabel="Image x (m)",ylabel="Image y (m)",aspect="equal",title=site.capitalize())
    ax.invert_yaxis()
    fig.colorbar(im,ax=ax,label="Estimated intensity (features/m²)")
    save(fig,out/"kde_intensity")
    return s,L

def main():
    rows=[]
    fig,axes=plt.subplots(1,3,figsize=(12,3.8),sharey=True)
    for site,ax in zip(("meadow","field","forest"),axes):
        s,L=analyze(site)
        rows.append(s)
        x=L.radius_m.to_numpy()
        ax.fill_between(x,L.csr_lower_pointwise_m.to_numpy(),L.csr_upper_pointwise_m.to_numpy(),alpha=.25,label="95% pointwise CSR")
        ax.plot(x,x,"k--",label="CSR")
        ax.plot(x,L.observed_L_m,label="Observed")
        ax.set(title=f"{site.capitalize()} (n={s['n']})",xlabel="r (m)")
    axes[0].set_ylabel("L(r) (m)")
    axes[0].legend(fontsize=8)
    save(fig,ROOT/"results"/"ripley_L_all_sites")
    table=pd.DataFrame(rows)
    table.to_csv(ROOT/"results"/"site_comparison.csv",index=False)
    print("RESULTS_CSV_START")
    print(table.to_csv(index=False))
    print("RESULTS_CSV_END")

if __name__=="__main__":
    main()
