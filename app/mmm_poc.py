"""MMM experimental isolado. Nenhum dado próprio é enviado ou alterado."""
import argparse, json, time, math
from pathlib import Path

def executar():
    import numpy as np
    import pandas as pd
    import arviz as az
    import pymc_marketing
    from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation
    rng=np.random.default_rng(1707)
    n=80
    a=rng.uniform(0,100,n); b=rng.uniform(0,100,n)
    def efeito(x,alpha):
        return np.array([sum(alpha**j*x[i-j] for j in range(min(i+1,4))) for i in range(n)])
    y=100+120*(1-np.exp(-efeito(a,.4)/90))+90*(1-np.exp(-efeito(b,.2)/70))+rng.normal(0,5,n)
    X=pd.DataFrame({"date":pd.date_range("2024-01-01",periods=n,freq="W"),"search":a,"social":b})
    model=MMM(date_column="date",channel_columns=["search","social"],
              adstock=GeometricAdstock(l_max=4),saturation=LogisticSaturation())
    t=time.perf_counter()
    idata=model.fit(X,y,draws=100,tune=150,chains=2,cores=1,random_seed=1707,
                    target_accept=.9,progressbar=False)
    summary=az.summary(idata,var_names=["adstock_alpha","saturation_beta","saturation_lam"])
    def finite(x):return float(x) if math.isfinite(float(x)) else None
    return {"tipo":"MMMProofOfConcept","natureza":"sintetico","motor":"PyMC-Marketing",
            "versao":pymc_marketing.__version__,"semanas":n,"canais":["search","social"],
            "chains":2,"draws_por_chain":100,"tune":150,
            "segundos":round(time.perf_counter()-t,3),
            "divergencias":int(idata.sample_stats["diverging"].sum()),
            "parametros":[{"nome":str(i),**{str(k):finite(v) for k,v in row.items()}} for i,row in summary.iterrows()],
            "limite":"PoC em dados sintéticos e amostragem curta; diagnósticos não implicam convergência, identificação causal, validação externa ou ROI utilizável."}

def main():
    p=argparse.ArgumentParser();p.add_argument("--saida",type=Path,required=True);a=p.parse_args()
    try:r=executar()
    except ImportError as exc:
        print("MMM opcional indisponível:",exc);return 2
    a.saida.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps(r,ensure_ascii=False,allow_nan=False));return 0
if __name__=="__main__":raise SystemExit(main())
