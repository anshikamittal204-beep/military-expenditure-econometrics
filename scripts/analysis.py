# %% 01 | Setup and validated sample
from pathlib import Path
import glob, itertools, json, shutil, warnings
import numpy as np
import pandas as pd
import scipy
from scipy import stats
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from IPython.display import display
warnings.filterwarnings("ignore", category=RuntimeWarning)
SEED=2023
rng=np.random.default_rng(SEED)
OUT=Path("military_expenditure_report_outputs")
FIG=OUT/"figures"; TAB=OUT/"tables"
FIG.mkdir(parents=True,exist_ok=True); TAB.mkdir(parents=True,exist_ok=True)
# Load the fixed 120-country analytical sample used in the final report.
# This is the already prepared sample, not the entire original matched dataset.
# Sample restrictions were established before this report; estimates remain conditional on them.
filename = "Military_Expenditure_Analytical_Sample_2023.csv"
import os
candidates = [
    Path(os.environ["MILITARY_SAMPLE_PATH"]) if os.environ.get("MILITARY_SAMPLE_PATH") else None,
    Path("data") / filename,
    Path(filename),
    Path("..") / "data" / filename,
]
data_path = next((p for p in candidates if p is not None and p.is_file()), None)
if data_path is None:
    try:
        from google.colab import files
    except ImportError:
        raise FileNotFoundError(
            "Obtain the authorised analytical CSV separately; put it in data/ or set MILITARY_SAMPLE_PATH. "
            "See data/README.md for source and input schema."
        ) from None
    uploaded = files.upload()
    if filename not in uploaded:
        raise FileNotFoundError(f"Upload the authorised CSV named {filename}.")
    data_path = Path(filename)
source = pd.read_csv(data_path)
yname="ME_GDP_pct"
raw=["GDP_per_capita","GDP_growth_pct","Political_stability","NMEB","Population","Arms_Imports_TIV_Millions","Conflict"]
tr=["ln_GDPpc","GDP_growth_pct","Political_stability","ln_NMEB","ln_Population","sqrt_Arms","Conflict"]
finalvars=["Political_stability","ln_NMEB","ln_Population","sqrt_Arms","Conflict","Conflict_Arms"]
fullvars=tr+["Conflict_Arms"]
LAM=.3478
labels={yname:"Military spending (% GDP)","GDP_per_capita":"GDP per capita (US$)","GDP_growth_pct":"GDP growth (%)","Political_stability":"Political stability (index)","NMEB":"NMEB (%)","Population":"Population (persons)","Arms_Imports_TIV_Millions":"Arms imports (million TIV)","Conflict":"Conflict indicator","ln_GDPpc":"ln GDP per capita","ln_NMEB":"ln NMEB","ln_Population":"ln population","sqrt_Arms":"√ arms imports","Conflict_Arms":"Conflict × √ arms","const":"Intercept","boxcox_y":"Box–Cox military burden"}
short={**labels,yname:"Military burden","GDP_per_capita":"GDP per capita","GDP_growth_pct":"GDP growth","Political_stability":"Stability","Population":"Population","Arms_Imports_TIV_Millions":"Arms imports","Conflict":"Conflict","NMEB":"NMEB"}
def prepare(d):
    d=d.copy().reset_index(drop=True)
    assert not d[["iso3",yname]+raw].isna().any().any()
    assert d.iso3.is_unique
    assert (d[[yname,"GDP_per_capita","NMEB","Population"]]>0).all().all()
    assert (d.Arms_Imports_TIV_Millions>=0).all()
    assert set(d.Conflict.unique())=={0,1}
    d["ln_GDPpc"]=np.log(d.GDP_per_capita);d["ln_NMEB"]=np.log(d.NMEB)
    d["ln_Population"]=np.log(d.Population)
    d["sqrt_Arms"]=np.sqrt(d.Arms_Imports_TIV_Millions)
    d["Conflict_Arms"]=d.Conflict*d.sqrt_Arms
    d["log_y"]=np.log(d[yname]);d["boxcox_y"]=np.expm1(LAM*np.log(d[yname]))/LAM
    return d
d=prepare(source)
assert len(d)==120 and d.neighbour_coverage_pct.min()>=70
N=len(d)
def save_table(name,table,index=True):
    table.to_csv(TAB/(name+".csv"),index=index)
    display(table.round(5) if isinstance(table,pd.DataFrame) else table)
    return table
sample=pd.DataFrame({"stage":["Fixed analytical sample used in report"],"n":[len(d)]})
save_table("01_sample_flow",sample,False)
save_table("02_validation",pd.DataFrame({"missing":d[[yname]+raw].isna().sum(),"nonpositive":(d[[yname]+raw]<=0).sum()}))
save_table("36_data_dictionary",pd.DataFrame([
["ME_GDP_pct","SIPRI military expenditure database","% GDP","Box–Cox λ=.3478"],
["GDP_per_capita","World Bank WDI NY.GDP.PCAP.CD","Current USD per person","ln"],
["GDP_growth_pct","World Bank WDI NY.GDP.MKTP.KD.ZG","Annual % growth","Level"],
["Political_stability","World Bank WGI PV.EST","Index","Level"],
["NMEB","Constructed from SIPRI + WDI NY.GDP.MKTP.CD + Natural Earth","% GDP","ln"],
["Population","World Bank WDI SP.POP.TOTL","Persons","ln"],
["Arms_Imports_TIV_Millions","SIPRI arms transfers database","Million TIV, not spending in USD","Square root"],
["Conflict","UCDP/PRIO ACD 26.1, 2023 primary-party indicator","0 or 1","Level + interaction"]],columns=["Variable","Source / indicator","Units","Regression form"]),False)

d.to_csv(TAB/"03_analysis_data_120.csv",index=False)
print("Sample validated:",N,"countries;",d.Conflict.value_counts().to_dict())

# %% 02 | Publication-style graph settings
NAVY="#17334D"; TEAL="#168C88"; GOLD="#D39C40"; RED="#B74E49"; GRAY="#8A9BA8"; GRID="#E3E9ED"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.labelsize":11,
"axes.titlesize":12,"axes.titleweight":"bold","axes.labelcolor":NAVY,"text.color":NAVY,
"xtick.color":NAVY,"ytick.color":NAVY,"axes.edgecolor":"#A8B6C2","axes.spines.top":False,
"axes.spines.right":False,"axes.grid":True,"grid.color":GRID,"grid.linewidth":.7,
"axes.axisbelow":True,"figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white"})
def finish(fig,name,title,subtitle=None):
    height=fig.get_figheight()
    fig.suptitle(title,x=.055,y=.99,ha="left",fontsize=19,color=NAVY,fontweight="bold")
    if subtitle: fig.text(.055,1-.47/height,subtitle,ha="left",fontsize=10,color="#526B7A")
    fig.tight_layout(rect=(.025,.025,.99,1-(.8 if subtitle else .47)/height))
    fig.savefig(FIG/(name+".png"),dpi=300,bbox_inches="tight",pad_inches=.15)
    fig.savefig(FIG/(name+".pdf"),bbox_inches="tight",pad_inches=.15)
    plt.show();plt.close(fig)
def smooth(x,y,frac=.65):
    x=np.asarray(x,float);y=np.asarray(y,float)
    gx=np.linspace(x.min(),x.max(),150); gy=[]
    k=max(3,int(np.ceil(frac*len(x))))
    for g in gx:
        dx=x-g; h=np.partition(abs(dx),k-1)[k-1]
        w=np.clip(1-(abs(dx)/max(h,1e-12))**3,0,1)**3
        Z=np.column_stack([np.ones(len(x)),dx])
        b=np.linalg.lstsq(Z*np.sqrt(w[:,None]),y*np.sqrt(w),rcond=None)[0]
        gy.append(b[0])
    return gx,np.array(gy)
def scatter(ax,x,y,fit=True):
    ax.scatter(x,y,s=22,alpha=.62,color=TEAL,edgecolors="white",linewidths=.35)
    if fit:
        xp,yp=smooth(x,y);ax.plot(xp,yp,color=RED,lw=2,label="Local linear smooth")
def density(ax,v,col=TEAL):
    v=np.asarray(v,float)
    ax.hist(v,bins="auto",density=True,color=col,alpha=.65,edgecolor="white")
    if np.ptp(v)>0:
        xx=np.linspace(v.min(),v.max(),250); ax.plot(xx,stats.gaussian_kde(v)(xx),color=NAVY,lw=1.8)
    ax.axvline(np.median(v),color=GOLD,lw=1.5,ls="--")
    ax.set_ylabel("Density")
def heat(ax,corr,clim=1):
    im=ax.imshow(corr,vmin=-clim,vmax=clim,cmap=LinearSegmentedColormap.from_list("div",[RED,"#F8FAFC",TEAL]))
    ax.set_xticks(range(len(corr.columns)),[short.get(c,c) for c in corr.columns],rotation=40,ha="right",fontsize=9)
    ax.set_yticks(range(len(corr.index)),[short.get(c,c) for c in corr.index],fontsize=9)
    for i in range(len(corr)):
        for j in range(len(corr.columns)):
            v=corr.iloc[i,j];ax.text(j,i,f"{v:.2f}",ha="center",va="center",fontsize=9,color="white" if abs(v)>.65 else NAVY)
    ax.grid(False);return im

# %% 03 | Exploratory data analysis
eda=d[[yname]+raw]
desc=eda.describe().T.rename(columns={"count":"N","std":"SD","25%":"Q1","50%":"Median","75%":"Q3"})
desc["Skewness"]=eda.skew();desc["Excess kurtosis"]=eda.kurt()
save_table("04_descriptive_statistics",desc)
grp=d.groupby("Conflict")[yname].agg(N="count",Mean="mean",SD="std",Min="min",Median="median",Max="max")
grp["Q1"]=d.groupby("Conflict")[yname].quantile(.25);grp["Q3"]=d.groupby("Conflict")[yname].quantile(.75)
save_table("05_conflict_group_statistics",grp)
save_table("06_raw_correlation",eda.corr())
fig,axs=plt.subplots(2,4,figsize=(15,8))
for ax,v in zip(axs.flat,eda.columns):
    if v=="Conflict":
        cnt=d.Conflict.value_counts().sort_index(); bars=ax.bar(["No conflict","Conflict"],cnt,color=[TEAL,GOLD],width=.6)
        ax.bar_label(bars,padding=3);ax.set_ylabel("Countries");ax.set_ylim(0,max(cnt)*1.2)
    else: density(ax,d[v])
    ax.set_title(labels[v],loc="left")
    if v!="Conflict":ax.xaxis.set_major_locator(MaxNLocator(4))
finish(fig,"01_distributions","Distribution of the study variables",f"2023 cross-section, n = {N}. Dashed line: median; navy curve: kernel density.")
fig,ax=plt.subplots(figsize=(9,5))
groups=[d.loc[d.Conflict==c,yname].values for c in [0,1]]
bp=ax.boxplot(groups,positions=[0,1],widths=.38,patch_artist=True,showfliers=False,medianprops={"color":NAVY,"linewidth":2})
for box,c in zip(bp["boxes"],[TEAL,GOLD]):box.set_facecolor(c);box.set_alpha(.35)
for i,g in enumerate(groups): ax.scatter(i+rng.uniform(-.17,.17,len(g)),g,s=23,c=[TEAL,GOLD][i],alpha=.65,edgecolor="white",linewidth=.3)
ax.set_xticks([0,1],[f"No recorded conflict (n={len(groups[0])})",f"Recorded conflict (n={len(groups[1])})"]);ax.set_ylabel(labels[yname]);ax.set_xlim(-.55,1.55)
finish(fig,"02_conflict_boxplot","Military burden by conflict status","Points are individual countries; boxes show the interquartile range.")
fig,axs=plt.subplots(2,3,figsize=(14,8))
for ax,v in zip(axs.flat,raw[:-1]):
    scatter(ax,d[v],d[yname]);ax.set_xlabel(labels[v]);ax.set_ylabel("Military spending (% GDP)");ax.set_title(f"Pearson r = {eda[v].corr(eda[yname]):.2f}",loc="left")
    ax.xaxis.set_major_locator(MaxNLocator(4))
finish(fig,"03_bivariate_scatter","Bivariate relationships with military burden","Red curves show local linear smooths; these are descriptive, not adjusted effects.")
fig,ax=plt.subplots(figsize=(9,7.5));im=heat(ax,eda.corr());fig.colorbar(im,ax=ax,shrink=.7,label="Pearson r")
finish(fig,"04_raw_correlation","Correlation matrix: original variables","All eight analysis variables, including the dependent variable.")

# %% 04 | OLS engine and baseline
# QR/SVD-based least squares; covariance and diagnostic formulae are explicit for reproducibility.
def fit(y,X,names=None):
    y=np.asarray(y,float);X=np.asarray(X,float)
    n,p=X.shape
    # Rescale columns before solving, preserving original coefficient units.
    scale=np.linalg.norm(X,axis=0);scale[scale==0]=1
    Z=X/scale
    U,s,Vt=np.linalg.svd(Z,full_matrices=False)
    rank=np.sum(s>np.finfo(float).eps*max(Z.shape)*s[0])
    if rank!=p: raise ValueError("Rank-deficient design")
    invZ=(Vt.T/s)@U.T;invX=invZ/scale[:,None]
    b=invX@y;pred=X@b;e=y-pred
    h=np.sum(U**2,axis=1);sse=e@e;sst=np.sum((y-y.mean())**2);df=n-p;mse=sse/df
    bread=invX@invX.T;cov=mse*bread
    hc3=(invX*(e/(1-h))**2)@invX.T
    r2=1-sse/sst;adj=1-(1-r2)*(n-1)/df
    f=((sst-sse)/(p-1))/mse if p>1 else np.nan;fp=stats.f.sf(f,p-1,df)
    aic=n*(np.log(2*np.pi)+1+np.log(sse/n))+2*p
    bic=aic+p*(np.log(n)-2)
    press=np.sum((e/(1-h))**2)
    return dict(y=y,X=X,n=n,p=p,df=df,b=b,pred=pred,e=e,h=h,sse=sse,sst=sst,mse=mse,bread=bread,cov=cov,hc3=hc3,r2=r2,adj=adj,F=f,Fp=fp,AIC=aic,BIC=bic,PRESS=press,names=names or [str(i) for i in range(p)],invX=invX)
def reg(frame,outcome,cols):
    return fit(frame[outcome],np.column_stack([np.ones(len(frame)),frame[cols]]),["const"]+cols)
def coef(m,robust=False):
    se=np.sqrt(np.diag(m["hc3"] if robust else m["cov"]));t=m["b"]/se;crit=stats.t.ppf(.975,m["df"])
    return pd.DataFrame({"Coefficient":m["b"],"SE":se,"t":t,"p":2*stats.t.sf(abs(t),m["df"]),"CI lower":m["b"]-crit*se,"CI upper":m["b"]+crit*se},index=m["names"])
def nested(reduced,expanded):
    q=expanded["p"]-reduced["p"];f=((reduced["sse"]-expanded["sse"])/q)/expanded["mse"]
    return f,stats.f.sf(f,q,expanded["df"])
def extend(m,extra):
    return fit(m["y"],np.column_stack([m["X"],extra]))
def reset(m,powers=(2,3)):
    z=(m["pred"]-m["pred"].mean())/m["pred"].std()
    return nested(m,extend(m,np.column_stack([z**i for i in powers])))
base=reg(d,yname,raw);trans=reg(d,yname,tr);inter=reg(d,yname,fullvars)
logm=reg(d,"log_y",fullvars);bc=reg(d,"boxcox_y",fullvars);fin=reg(d,"boxcox_y",finalvars)
models={"Raw additive":base,"Transformed X":trans,"Interaction (level Y)":inter,"Log Y + interaction":logm,"Box–Cox full":bc,"Box–Cox selected":fin}
for k,m in models.items():save_table("07_coef_"+str(list(models).index(k)+1),coef(m))
def summary(m):return {k:m[k] for k in ["n","p","r2","adj","F","Fp","AIC","BIC","PRESS"]}
save_table("08_model_comparison",pd.DataFrame({k:summary(m) for k,m in models.items()}).T)
anova=pd.DataFrame({"df":[base["p"]-1,base["df"],base["n"]-1],"SS":[base["sst"]-base["sse"],base["sse"],base["sst"]],"MS":[(base["sst"]-base["sse"])/(base["p"]-1),base["mse"],np.nan],"F":[base["F"],np.nan,np.nan],"p":[base["Fp"],np.nan,np.nan]},index=["Regression","Residual","Total"])
save_table("09_baseline_ANOVA",anova)
def cpr_plot(m,cols,name,title):
    fig,axs=plt.subplots(2,3,figsize=(14,8))
    for ax,v in zip(axs.flat,cols):
        j=m["names"].index(v);x=m["X"][:,j];component=m["b"][j]*x+m["e"]
        scatter(ax,x,component); order=np.argsort(x);ax.plot(x[order],m["b"][j]*x[order],color=NAVY,ls="--",lw=1.5)
        ax.set_xlabel(labels[v]);ax.set_ylabel("Component + residual");ax.xaxis.set_major_locator(MaxNLocator(4))
    finish(fig,name,title,"Dashed navy: fitted component; red: local smooth. Each fit includes the conflict indicator.")
cpr_plot(base,raw[:-1],"05_baseline_CCPR","Baseline component-plus-residual plots")
cpr_plot(trans,tr[:-1],"06_transformed_CCPR","Component-plus-residual plots after transforming predictors")
fig,axs=plt.subplots(2,3,figsize=(14,8))
for ax,v in zip(axs.flat,tr[:-1]):
    j=trans["names"].index(v);Z=np.delete(trans["X"],j,axis=1);uy=trans["y"]-Z@np.linalg.lstsq(Z,trans["y"],rcond=None)[0];x=trans["X"][:,j];ux=x-Z@np.linalg.lstsq(Z,x,rcond=None)[0]
    scatter(ax,ux,uy,False);xx=np.sort(ux);ax.plot(xx,trans["b"][j]*xx,color=NAVY,lw=2)
    ax.set_xlabel(labels[v]+" residual");ax.set_ylabel("Military burden residual")
finish(fig,"07_partial_regression","Added-variable plots after predictor transformation","Each axis removes the linear contribution of all other regressors, including conflict.")
fig,axs=plt.subplots(2,3,figsize=(14,8))
for ax,v in zip(axs.flat,raw[:-1]):
    j=base["names"].index(v);Z=np.delete(base["X"],j,axis=1);zs=np.linalg.norm(Z,axis=0);Z=Z/zs
    uy=base["y"]-Z@np.linalg.lstsq(Z,base["y"],rcond=None)[0];x=base["X"][:,j];ux=x-Z@np.linalg.lstsq(Z,x,rcond=None)[0]
    scatter(ax,ux,uy,False);xx=np.sort(ux);ax.plot(xx,base["b"][j]*xx,color=NAVY,lw=2)
    ax.set_xlabel(labels[v]+" residual");ax.set_ylabel("Military burden residual")
finish(fig,"21_baseline_partial_regression","Baseline added-variable plots","Residualized axes isolate the linear association conditional on all remaining predictors.")


# %% 05 | Functional-form investigations
extra=[]
for v in ["GDP_per_capita","NMEB","Population"]:
    x=d[v].values; q=x*np.log(x);Z=np.column_stack([np.ones(N),x]);extra.append(q-Z@np.linalg.lstsq(Z,q,rcond=None)[0])
bt=extend(base,np.column_stack(extra));bt["names"]=base["names"]+["GDPpc × ln GDPpc","NMEB × ln NMEB","Population × ln population"]
save_table("10_box_tidwell_terms",coef(bt).tail(3))
save_table("35_box_tidwell_orthogonal_VIF",pd.DataFrame({"VIF":np.diag(np.linalg.inv(np.corrcoef(bt["X"][:,1:],rowvar=False)))},index=bt["names"][1:]))

powers=[-2,-1,-.5,0,.5,1,2];fp_rows=[]
for v in ["GDP_per_capita","NMEB","Population"]:
    for a in powers:
        temp=d.copy();temp[v]=np.log(d[v]) if a==0 else d[v].astype(float)**a
        m=reg(temp,yname,raw);fp_rows.append([v,a,m["r2"],m["AIC"]])
for a,form in [("level",d.Arms_Imports_TIV_Millions),("sqrt",d.sqrt_Arms),("log1p",np.log1p(d.Arms_Imports_TIV_Millions))]:
    temp=d.copy();temp["sqrt_Arms"]=form;m=reg(temp,yname,tr);fp_rows.append(["Arms imports",a,m["r2"],m["AIC"]])
save_table("11_candidate_powers",pd.DataFrame(fp_rows,columns=["Variable","Power/form","R2","AIC"]),False)
q=trans["X"][:,1:7];q=(q-q.mean(0))/q.std(0)
testrows=[["Box–Tidwell (joint)",*nested(base,bt)],["Transformed joint squares",*nested(trans,extend(trans,q*q))]]
for v in ["ln_NMEB","sqrt_Arms"]:
    j=trans["names"].index(v);x=trans["X"][:,j];testrows.append([v+" squared",*nested(trans,extend(trans,((x-x.mean())/x.std())**2))])
for k,m in models.items():
    testrows.append([k+" RESET (2,3)",*reset(m)])
    testrows.append([k+" RESET (2 only)",*reset(m,(2,))])
testrows.append(["Level-Y interaction incremental F",*nested(trans,inter)])
save_table("12_functional_form_tests",pd.DataFrame(testrows,columns=["Test","F","p"]),False)
fig,axs=plt.subplots(4,2,figsize=(12,12))
for row,(a,b) in enumerate([("GDP_per_capita","ln_GDPpc"),("NMEB","ln_NMEB"),("Population","ln_Population"),("Arms_Imports_TIV_Millions","sqrt_Arms")]):
    for ax,v,c in [(axs[row,0],a,GRAY),(axs[row,1],b,TEAL)]:
        density(ax,d[v],c);ax.set_title(labels[v],loc="left")
finish(fig,"08_predictor_transformations","Predictor distributions before and after transformation","Original values on the left; selected transformations on the right.")
fig,axs=plt.subplots(1,3,figsize=(13,4.5))
for ax,v,lab in zip(axs,[yname,"log_y","boxcox_y"],["Original","Natural log","Box–Cox (λ = 0.3478)"]):
    density(ax,d[v]);ax.set_title(lab,loc="left");ax.set_xlabel("Outcome value")
finish(fig,"09_outcome_transformations","Comparing dependent-variable transformations","The agreed Box–Cox parameter is fixed, not re-selected.")
lambdas=np.linspace(-.6,1.1,171)
ll=[]
for lam in lambdas:
    yt=np.log(d[yname]) if abs(lam)<1e-12 else np.expm1(lam*np.log(d[yname]))/lam
    mm=fit(yt,bc["X"])
    ll.append(-N/2*np.log(mm["sse"]/N)+(lam-1)*np.log(d[yname]).sum())
fig,ax=plt.subplots(figsize=(9,5));ax.plot(lambdas,ll,color=TEAL,lw=2.4);ax.axvline(LAM,color=GOLD,ls="--",label="Fixed λ = 0.3478");ax.set_xlabel("Box–Cox λ");ax.set_ylabel("Profile log-likelihood (up to a constant)");ax.legend()
finish(fig,"22_boxcox_profile","Box–Cox profile likelihood (regression-based)","The fixed project value is shown for context; no re-selection is used.")

# Timor-Leste check on the transformed additive model
tm=reg(d.loc[d.iso3!="TLS"],yname,tr)
save_table("13_timor_leste_sensitivity",pd.DataFrame({"Full":coef(trans).Coefficient,"Without Timor-Leste":coef(tm).Coefficient}))
print("Timor-Leste sensitivity RESET:",reset(trans),reset(tm))

# %% 06 | Residual diagnostics across models
def normality(m):
    e=m["e"];z=np.sort((e-e.mean())/e.std(ddof=1));n=len(e);F=stats.norm.cdf(z);i=np.arange(1,n+1)
    lill=max(np.max(i/n-F),np.max(F-(i-1)/n))
    # Monte-Carlo reference distribution for an estimated normal mean and SD, seeded.
    sim=np.random.default_rng(SEED).normal(size=(20000,n));sim.sort(axis=1);sim=(sim-sim.mean(1)[:,None])/sim.std(1,ddof=1)[:,None]
    c=stats.norm.cdf(sim);D=np.maximum(np.max(i/n-c,axis=1),np.max(c-(i-1)/n,axis=1))
    ad=-n-np.sum((2*i-1)*(np.log(np.clip(F,1e-15,1))+np.log(np.clip(1-F[::-1],1e-15,1))))/n
    ads=-n-np.sum((2*i-1)*(np.log(np.clip(c,1e-15,1))+np.log(np.clip(1-c[:,::-1],1e-15,1))),axis=1)/n
    return {"Shapiro–Wilk":stats.shapiro(e),"Anderson–Darling (MC)":(ad,(1+(ads>=ad).sum())/(len(ads)+1)),"Lilliefors (MC)":(lill,(1+(D>=lill).sum())/(len(D)+1)),"Jarque–Bera":stats.jarque_bera(e),"D’Agostino omnibus":stats.normaltest(e)}
def variance_tests(m):
    X=m["X"];e=m["e"];n,p=X.shape;z=e*e;aux=fit(z,X)
    classic=(aux["sst"]-aux["sse"])/(2*np.mean(z)**2);koen=n*aux["r2"]
    # White test: retain independent columns of raw pairwise products.
    from scipy.linalg import qr
    W=np.column_stack([X[:,i]*X[:,j] for i in range(p) for j in range(i,p)])
    scale=np.linalg.norm(W,axis=0);scale[scale==0]=1;_,R,piv=qr(W/scale,pivoting=True,mode="economic")
    rank=np.sum(abs(np.diag(R))>1e-10);white=fit(z,W[:,piv[:rank]])
    # Goldfeld–Quandt: original outcome and design, sorted by GDP per capita; two-sided, midpoint split.
    order_gq=np.argsort(d.GDP_per_capita.to_numpy(),kind="stable");a,b=np.array_split(order_gq,2);ma=fit(m["y"][a],X[a]);mb=fit(m["y"][b],X[b])
    gq=mb["mse"]/ma["mse"];gp=min(1,2*min(stats.f.sf(gq,mb["df"],ma["df"]),stats.f.cdf(gq,mb["df"],ma["df"])))
    order=np.argsort(m["pred"])
    groups=[e[k] for k in np.array_split(order,3)]
    return {"Classic Breusch–Pagan":(classic,stats.chi2.sf(classic,p-1)),"Koenker BP":(koen,stats.chi2.sf(koen,p-1)),"White":(n*white["r2"],stats.chi2.sf(n*white["r2"],rank-1)),"Goldfeld–Quandt (GDPpc, two-sided)":(gq,gp),"Bartlett (3 fitted groups)":stats.bartlett(*groups)}
norm_rows=[];het_rows=[]
for k,m in models.items():
    for test,(stat,pval) in normality(m).items():norm_rows.append([k,test,stat,pval,"Reject" if pval<.05 else "Do not reject"])
    try: vt=variance_tests(m)
    except ValueError:
        # Sparse conflict-interaction support may cause rank deficiency in a split.
        # GQ has no valid full-rank split; remaining tests run with pseudoinverse-free rank reduction.
        vt={}
        X=m["X"];e=m["e"];n,p=X.shape;z=e**2;aux=fit(z,X)
        classic=(aux["sst"]-aux["sse"])/(2*np.mean(z)**2);koen=n*aux["r2"]
        from scipy.linalg import qr
        W=np.column_stack([X[:,i]*X[:,j] for i in range(p) for j in range(i,p)]);sc=np.linalg.norm(W,axis=0);sc[sc==0]=1;_,R,piv=qr(W/sc,pivoting=True,mode="economic");rank=np.sum(abs(np.diag(R))>1e-10);white=fit(z,W[:,piv[:rank]])
        order=np.argsort(m["pred"]);vt={"Classic Breusch–Pagan":(classic,stats.chi2.sf(classic,p-1)),"Koenker BP":(koen,stats.chi2.sf(koen,p-1)),"White":(n*white["r2"],stats.chi2.sf(n*white["r2"],rank-1)),"Goldfeld–Quandt (GDPpc, two-sided)":(np.nan,np.nan),"Bartlett (3 fitted groups)":stats.bartlett(*[e[k] for k in np.array_split(order,3)])}
    for test,(stat,pval) in vt.items():het_rows.append([k,test,stat,pval,"Not estimable" if np.isnan(pval) else ("Reject" if pval<.05 else "Do not reject")])
save_table("14_normality_tests",pd.DataFrame(norm_rows,columns=["Model","Test","Statistic","p","Decision"]),False)
save_table("15_heteroskedasticity_tests",pd.DataFrame(het_rows,columns=["Model","Test","Statistic","p","Decision"]),False)
def external(m):
    e=m["e"];h=m["h"];s2=(m["sse"]-e**2/(1-h))/(m["df"]-1)
    return e/np.sqrt(s2*(1-h)),s2
fig,axs=plt.subplots(3,2,figsize=(11,10))
for row,(name,m) in enumerate([("Raw additive",base),("Log outcome",logm),("Box–Cox selected",fin)]):
    ax=axs[row,0];density(ax,m["e"]);ax.set_title(name+" residuals",loc="left")
    ax=axs[row,1];(theo,obs),(slope,intercept,r)=stats.probplot(m["e"]);ax.scatter(theo,obs,color=TEAL,s=21,alpha=.7);ax.plot(theo,slope*theo+intercept,color=RED,lw=1.7);ax.set_title(name+" Q–Q",loc="left");ax.set_xlabel("Theoretical normal quantile");ax.set_ylabel("Observed residual")
finish(fig,"10_residual_normality","Residual normality before and after transformation","Histograms and Q–Q plots, with fitted normal reference lines.")
fig,axs=plt.subplots(3,2,figsize=(12,10))
for row,(name,m) in enumerate([("Raw additive",base),("Transformed X",trans),("Box–Cox selected",fin)]):
    sr,_=external(m);ax=axs[row,0];scatter(ax,m["pred"],sr);ax.axhline(0,color=NAVY,ls="--");ax.set_xlabel("Fitted values");ax.set_ylabel("Externally studentized residual");ax.set_title(name+" : residual vs fitted",loc="left")
    ax=axs[row,1];scatter(ax,m["pred"],np.sqrt(abs(sr)));ax.set_xlabel("Fitted values");ax.set_ylabel("√ |studentized residual|");ax.set_title(name+" : scale-location",loc="left")
finish(fig,"11_residual_diagnostics","Residual patterns and scale-location diagnostics","Each outcome scale is shown in its own fitted-value units.")

# %% 07 | Hierarchy-compliant model selection and multicollinearity
rows=[]
for k in range(1,len(fullvars)+1):
    for cols in itertools.combinations(fullvars,k):
        if "Conflict_Arms" in cols and not {"Conflict","sqrt_Arms"}.issubset(cols):continue
        m=reg(d,"boxcox_y",list(cols))
        rows.append({"Predictors":" + ".join(cols),"p":m["p"],"R2":m["r2"],"AdjR2":m["adj"],"Cp":m["sse"]/bc["mse"]-N+2*m["p"],"PRESS":m["PRESS"],"AIC":m["AIC"],"BIC":m["BIC"]})
subsets=pd.DataFrame(rows).sort_values("Cp");assert len(subsets)==159
subsets["Cp_minus_p"]=subsets.Cp-subsets.p
save_table("16_all_159_subsets",subsets,False)
best=subsets.loc[subsets.groupby("p").Cp.idxmin()].sort_values("p")
save_table("17_best_by_model_size",best,False)
winner=subsets.iloc[0];assert set(winner.Predictors.split(" + "))==set(finalvars)
fig,axs=plt.subplots(2,2,figsize=(12,8))
for ax,v,title in zip(axs.flat,["AdjR2","Cp","AIC","BIC"],["Adjusted R² (higher is better)","Mallows’ Cp (lower is better)","AIC (lower is better)","BIC (lower is better)"]):
    ax.scatter(subsets.p,subsets[v],color=GRAY,alpha=.28,s=18); idx=subsets.groupby("p")[v].idxmax() if v=="AdjR2" else subsets.groupby("p")[v].idxmin();b=subsets.loc[idx].sort_values("p")
    ax.plot(b.p,b[v],color=TEAL,marker="o",lw=1.7);ax.scatter(winner.p,winner[v],color=RED,s=85,marker="D",zorder=4,label="Selected model")
    if v=="Cp":ax.plot(b.p,b.p,color=NAVY,ls="--",label="Cp = p")
    ax.set_title(title,loc="left");ax.set_xlabel("Parameters including intercept");ax.set_xticks(range(2,10));ax.legend(fontsize=8,loc="best")
finish(fig,"12_model_selection","Model selection across 159 hierarchical specifications","All candidates use the same 120 countries and Box–Cox outcome.")
X=fin["X"][:,1:];Z=(X-X.mean(0))/X.std(0,ddof=1);corr=np.corrcoef(X,rowvar=False);vif=np.diag(np.linalg.inv(corr))
save_table("18_VIF",pd.DataFrame({"VIF":vif},index=finalvars))
# Condition indices and variance-decomposition proportions on standardized predictors.
def condition(Z,names):
    _,s,Vt=np.linalg.svd(Z,full_matrices=False);lambda_=s*s;ci=s[0]/s;phi=Vt.T**2/lambda_;prop=phi/phi.sum(1)[:,None]
    return pd.DataFrame(np.column_stack([lambda_,ci,prop.T]),columns=["Eigenvalue","Condition index"]+names,index=np.arange(1,len(s)+1))
save_table("19_standardized_condition_decomposition",condition(Z,finalvars))
# Supplemental uncentered, unit-length scaled design including intercept.
A=fin["X"];As=A/np.linalg.norm(A,axis=0)
save_table("20_intercept_augmented_condition_decomposition",condition(As,fin["names"]))
save_table("21_intercept_augmented_VIF",pd.DataFrame({"Uncentered VIF":np.diag(np.linalg.inv(As.T@As))},index=fin["names"]))
save_table("22_selected_correlation",d[finalvars].corr())
fig,ax=plt.subplots(figsize=(8.5,6.6));im=heat(ax,d[finalvars].corr());fig.colorbar(im,ax=ax,shrink=.7)
finish(fig,"13_selected_correlation","Correlations among selected regressors","Pairwise correlations complement variance inflation factors and condition indices.")

# %% 08 | Full influence analysis
def influence(m,frame):
    n,p=m["n"],m["p"];h=m["h"];e=m["e"];t,s2=external(m)
    cooks=e**2/(p*m["mse"])*h/(1-h)**2
    dffits=t*np.sqrt(h/(1-h))
    dfb=(m["invX"].T*e[:,None]/(1-h[:,None]))/np.sqrt(s2[:,None]*np.diag(m["bread"]))
    covratio=(s2/m["mse"])**p/(1-h)
    I=pd.DataFrame({"Country":frame.country_name.values,"ISO3":frame.iso3.values,"Leverage":h,"External studentized":t,"Cook D":cooks,"DFFITS":dffits,"Max abs DFBETAS":np.abs(dfb).max(1),"COVRATIO":covratio})
    cut={"Leverage":2*p/n,"External studentized":3,"Cook D":4/n,"DFFITS":2*np.sqrt(p/n),"Max abs DFBETAS":2/np.sqrt(n),"COVRATIO lower":1-3*p/n,"COVRATIO upper":1+3*p/n}
    for col in ["Leverage","External studentized","Cook D","DFFITS","Max abs DFBETAS"]:I[col+" flag"]=abs(I[col])>cut[col]
    I["Residual >2 flag"]=abs(t)>2;I["COVRATIO flag"]=(covratio<cut["COVRATIO lower"])|(covratio>cut["COVRATIO upper"])
    flagcols=[c for c in I if c.endswith("flag") and c!="Residual >2 flag"];I["Primary flags"]=I[flagcols].sum(1)
    return I,pd.DataFrame(dfb,columns=m["names"],index=frame.country_name),cut
I,dfb,cut=influence(fin,d)
save_table("23_influence_all_countries",I.sort_values("Cook D",ascending=False),False)
save_table("24_DFBETAS_all_coefficients",dfb)
flags=pd.DataFrame({"Cutoff":[f"{cut['Leverage']:.5f}","|t| > 3","|t| > 2 (supplemental)",f"{cut['Cook D']:.5f}",f"{cut['DFFITS']:.5f}",f"{cut['Max abs DFBETAS']:.5f}",f"[{cut['COVRATIO lower']:.3f}, {cut['COVRATIO upper']:.3f}]"],"Flagged":[I[c].sum() for c in ["Leverage flag","External studentized flag","Residual >2 flag","Cook D flag","DFFITS flag","Max abs DFBETAS flag","COVRATIO flag"]]},index=["Leverage","Studentized residual","Supplemental residual","Cook D","DFFITS","DFBETAS","COVRATIO"])
save_table("25_influence_thresholds",flags)
flagged=I.loc[I["Primary flags"]>0].sort_values(["Primary flags","Cook D"],ascending=False)
save_table("26_consolidated_flags",flagged,False)
def ranked_plot(ax,col,threshold,signed=False):
    v=I[col].values;rank=np.argsort(abs(v));val=v[rank];ix=np.arange(N);flag=abs(val)>threshold
    ax.vlines(ix,0,val,color=np.where(flag,RED,GRAY),lw=1.25);ax.scatter(ix,val,color=np.where(flag,RED,TEAL),s=15)
    ax.axhline(threshold,color=GOLD,ls="--"); 
    if signed:ax.axhline(-threshold,color=GOLD,ls="--")
    for z,j in enumerate(np.argsort(abs(val))[-3:]):
        ax.annotate(I.Country.iloc[rank[j]],(ix[j],val[j]),xytext=(-10-15*(2-z),9+13*(2-z) if val[j]>=0 else -13-11*(2-z)),textcoords="offset points",ha="right",fontsize=8,arrowprops={"arrowstyle":"-","color":GRAY,"lw":.6})
    ax.set_xlabel("Countries ranked by absolute diagnostic");ax.set_ylabel(col)
fig,axs=plt.subplots(2,2,figsize=(12,8))
for ax,col in zip(axs.flat,["Leverage","Cook D","DFFITS","External studentized"]):
    ranked_plot(ax,col,cut[col],col in ["DFFITS","External studentized"]);ax.set_title(col,loc="left")
finish(fig,"14_influence_ranked","Influence and outlier diagnostics","Red points exceed the primary screening thresholds; thresholds are not deletion rules.")
fig,ax=plt.subplots(figsize=(9,6));size=25+I["Cook D"]*1200
ax.scatter(I.Leverage,I["External studentized"],s=size,color=np.where(I["Cook D flag"],RED,TEAL),alpha=.65,edgecolor="white")
ax.axvline(cut["Leverage"],color=GOLD,ls="--");ax.axhline(2,color=GRAY,ls=":");ax.axhline(-2,color=GRAY,ls=":");ax.axhline(3,color=GOLD,ls="--");ax.axhline(-3,color=GOLD,ls="--")
offsets={"Moldova":(5,6),"Algeria":(16,25),"Russia":(48,-5),"Haiti":(5,5),"Israel":(6,5),"Azerbaijan":(7,-12)}
for _,r in I.nlargest(6,"Cook D").iterrows():ax.annotate(r["Country"],(r.Leverage,r["External studentized"]),xytext=offsets.get(r["Country"],(5,5)),textcoords="offset points",fontsize=9,arrowprops={"arrowstyle":"-","color":GRAY,"lw":.6})
ax.set_xlabel("Leverage (hat value)");ax.set_ylabel("Externally studentized residual")
finish(fig,"15_leverage_residuals","Leverage versus studentized residuals","Marker size reflects Cook’s distance; red indicates Cook’s D > 4/n.")
top=I.nlargest(15,"Max abs DFBETAS").Country;mat=dfb.loc[top]
fig,ax=plt.subplots(figsize=(10,8));lim=max(abs(mat.to_numpy()).max(),.25);im=ax.imshow(mat,vmin=-lim,vmax=lim,cmap=LinearSegmentedColormap.from_list("dfb",[RED,"#F6FAFC",TEAL]))
ax.set_xticks(range(len(mat.columns)),[short.get(c,c) for c in mat.columns],rotation=35,ha="right");ax.set_yticks(range(len(mat)),mat.index);ax.grid(False)
for i in range(len(mat)):
    for j in range(len(mat.columns)):
        v=mat.iloc[i,j];ax.text(j,i,f"{v:.2f}",ha="center",va="center",fontsize=9,color="white" if abs(v)>.55*lim else NAVY,fontweight="bold" if abs(v)>cut["Max abs DFBETAS"] else "normal")
fig.colorbar(im,ax=ax,shrink=.8,label="Signed DFBETAS")
finish(fig,"16_dfbetas_heatmap","Coefficient-specific influence: DFBETAS","15 countries with the largest absolute DFBETAS. Bold values exceed 2/√n.")
fig,ax=plt.subplots(figsize=(10,5));ranked_plot(ax,"Max abs DFBETAS",cut["Max abs DFBETAS"])
finish(fig,"17_max_dfbetas","Maximum absolute DFBETAS by country","The maximum includes the intercept and all six slope coefficients.")
fig,ax=plt.subplots(figsize=(10,5));v=I.COVRATIO;order=np.argsort(v);f=I["COVRATIO flag"].iloc[order].values
ax.scatter(range(N),v.iloc[order],c=np.where(f,RED,TEAL),s=22);ax.axhline(cut["COVRATIO lower"],color=GOLD,ls="--");ax.axhline(cut["COVRATIO upper"],color=GOLD,ls="--");ax.axhline(1,color=NAVY,lw=1)
ax.set_ylabel("COVRATIO");ax.set_xlabel("Countries ranked by COVRATIO")
finish(fig,"18_covratio","Influence on coefficient covariance","Dashed lines mark 1 ± 3p/n; points outside the interval are flagged.")

# %% 09 | Sensitivity and formal inference
trim=d.loc[~d.iso3.isin(I.loc[I["Cook D flag"],"ISO3"])];trimfit=reg(trim,"boxcox_y",finalvars)
sens={"Primary (120)":fin,"Cook-screened (114)":trimfit}
save_table("28_sensitivity_fit",pd.DataFrame({k:summary(m) for k,m in sens.items()}).T)
senscoef=pd.concat({k:coef(m)[["Coefficient","p"]] for k,m in sens.items()},axis=1)
save_table("29_sensitivity_coefficients",senscoef)
save_table("30_overall_F_tests",pd.DataFrame([{ "Model":k,"df numerator":m["p"]-1,"df denominator":m["df"],"F":m["F"],"p":m["Fp"]} for k,m in models.items()]),False)
hyp=coef(fin).drop(index="const").copy();hyp["Decision 5%"]=np.where(hyp.p<.05,"Reject H0","Do not reject H0")
save_table("31_individual_hypotheses",hyp)
def contrast(m,w,robust=False):
    w=np.asarray(w);est=w@m["b"];se=np.sqrt(w@(m["hc3"] if robust else m["cov"])@w);t=est/se;crit=stats.t.ppf(.975,m["df"])
    return [est,se,t,2*stats.t.sf(abs(t),m["df"]),est-crit*se,est+crit*se]
w0=np.zeros(fin["p"]);w0[fin["names"].index("sqrt_Arms")]=1;wi=np.zeros(fin["p"]);wi[-1]=1
ct=pd.DataFrame([contrast(fin,w0),contrast(fin,w0+wi),contrast(fin,wi)],index=["No conflict slope","Conflict slope (sum)","Difference in slopes"],columns=["Estimate","SE","t","p","CI lower","CI upper"])
save_table("32_interaction_slopes",ct)
ct3=pd.DataFrame([contrast(fin,w0,True),contrast(fin,w0+wi,True),contrast(fin,wi,True)],index=ct.index,columns=ct.columns);save_table("33_interaction_slopes_HC3",ct3)
fig,ax=plt.subplots(figsize=(9.5,5.8))
for c,color in [(0,TEAL),(1,GOLD)]:
    # Each line is restricted to its own observed range; other controls fixed at medians.
    group=d.loc[d.Conflict==c];xx=np.linspace(group.sqrt_Arms.min(),group.sqrt_Arms.max(),200)
    design=np.column_stack([np.ones(len(xx)),np.repeat(d.Political_stability.median(),len(xx)),np.repeat(d.ln_NMEB.median(),len(xx)),np.repeat(d.ln_Population.median(),len(xx)),xx,np.repeat(c,len(xx)),xx*c])
    yhat=design@fin["b"];se=np.sqrt(np.einsum("ij,jk,ik->i",design,fin["cov"],design));crit=stats.t.ppf(.975,fin["df"])
    ax.plot(xx,yhat,color=color,lw=2.6,label="Recorded conflict" if c else "No recorded conflict");ax.fill_between(xx,yhat-crit*se,yhat+crit*se,color=color,alpha=.18)
    ax.plot(group.sqrt_Arms,np.repeat(.015+(.02*c),len(group)), "|",color=color,alpha=.3,markersize=6,transform=ax.get_xaxis_transform())
ax.set_xlabel("Square root of arms imports (million TIV)");ax.set_ylabel("Fitted Box–Cox military burden");ax.legend()
finish(fig,"19_interaction","Arms imports and military burden by conflict status","Other covariates held at sample medians; shaded bands are 95% confidence intervals for fitted means.")
# %% 10 | Classical and HC3 inference
cl=coef(fin);hc=coef(fin,True)
rob=pd.DataFrame({"Estimate":fin["b"],"OLS SE":cl.SE,"OLS p":cl.p,"HC3 SE":hc.SE,"HC3 p":hc.p},index=fin["names"])
save_table("34_classical_HC3",rob)
meta={"lambda":LAM,"seed":SEED,"n":N,"selected":summary(fin),"conflict_counts":{str(k):int(v) for k,v in d.Conflict.value_counts().items()},"packages":{"numpy":np.__version__,"pandas":pd.__version__,"scipy":scipy.__version__,"matplotlib":matplotlib.__version__}}
(OUT/"run_summary.json").write_text(json.dumps(meta,indent=2))
print("All outputs saved to",OUT.resolve())
# %% 11 | Download the figures and tables in Colab
archive=shutil.make_archive("Military_Expenditure_Report_Outputs","zip",OUT)
print("ZIP created:",archive)
try:
    from google.colab import files
    files.download(archive)
except ImportError:
    pass
