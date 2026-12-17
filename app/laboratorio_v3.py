"""Laboratório A/B com SciPy: Fisher e IC de Wilson por grupo.
Somente grupos independentes e binomiais; sem conclusão automática de causalidade.
"""
import argparse,json,math

def wilson(k,n,z=1.959963984540054):
    p=k/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [max(0,mid-half),min(1,mid+half)]

def comparar(a,b,*,randomizado=False):
    from scipy.stats import fisher_exact
    def check(x):
        k,n=x["sucessos"],x["expostos"]
        if type(k) is not int or type(n) is not int or not 0<=k<=n or n<1:raise ValueError("Contagem binomial inválida")
        return k,n
    ka,na=check(a);kb,nb=check(b)
    pa,pb=ka/na,kb/nb;ia,ib=wilson(ka,na),wilson(kb,nb)
    p=float(fisher_exact([[ka,na-ka],[kb,nb-kb]],alternative="two-sided").pvalue)
    diff=pb-pa
    # Newcombe hybrid-score interval for difference of independent proportions.
    lo=max(-1,diff-math.sqrt((pb-ib[0])**2+(ia[1]-pa)**2))
    hi=min(1,diff+math.sqrt((ib[1]-pb)**2+(pa-ia[0])**2))
    return {"schema":"ExperimentResult/3","a":{"taxa":pa,"ic95_wilson":ia,"n":na},"b":{"taxa":pb,"ic95_wilson":ib,"n":nb},"efeito_absoluto_b_menos_a":diff,"ic95_newcombe":[lo,hi],"p_fisher_bilateral":p,"classificacao":"randomizacao_declarada_nao_auditada" if randomizado else "observacional","aviso":"Não autoriza concluir causalidade; verificar plano prévio, independência, métrica e amostra."}

def holm(p_values):
    if any(not isinstance(p,(int,float)) or not math.isfinite(p) or not 0<=p<=1 for p in p_values):raise ValueError("p inválido")
    indexed=sorted(enumerate(p_values),key=lambda x:x[1]);out=[0.0]*len(indexed);running=0.0
    for rank,(i,p) in enumerate(indexed):
        running=max(running,min(1.0,(len(indexed)-rank)*p));out[i]=running
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("a_sucessos",type=int);p.add_argument("a_expostos",type=int);p.add_argument("b_sucessos",type=int);p.add_argument("b_expostos",type=int);p.add_argument("--randomizado",action="store_true");a=p.parse_args()
    print(json.dumps(comparar({"sucessos":a.a_sucessos,"expostos":a.a_expostos},{"sucessos":a.b_sucessos,"expostos":a.b_expostos},randomizado=a.randomizado),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
