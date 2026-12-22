"""Aprende no grafo do Analista a selecionar previsões agregadas; não as executa na produção."""
import math
from statistics import mean
from .grafo_aprendizado import GrafoAprendizado

METHODS=('media7','persistencia','sazonal7','tendencia14')
TASK='qualidade_previsao_agregada_v1'
def _validate(history):
    h=list(history)
    if len(h)<28 or any(not math.isfinite(x) or x<0 for x in h):
        raise ValueError('São necessários 28 ou mais valores diários agregados e não negativos.')
    return h

def candidates(history,horizon=7):
    h=_validate(history)
    if not isinstance(horizon,int) or not 1<=horizon<=7:raise ValueError('Horizonte deve estar entre 1 e 7.')
    tail=h[-14:]; avg=mean(tail)
    slope=sum((i-6.5)*(v-avg) for i,v in enumerate(tail))/227.5
    return dict(media7=[mean(h[-7:])]*horizon,persistencia=[h[-1]]*horizon,
                sazonal7=h[-7:][:horizon],tendencia14=[max(0.,avg+slope*(i+7.5)) for i in range(horizon)])

def state(history):
    h=_validate(history); h=h[-28:]
    err7=mean(abs(a-b) for a,b in zip(h[7:],h[:-7]))
    err1=mean(abs(a-b) for a,b in zip(h[1:],h[:-1]))
    if err7<.5*err1:return 'periodicidade7'
    dif=max(abs(mean(h[-7:])-mean(h[:7])),0.)
    if dif>max(.12*max(1.,mean(h)),2.1*err1):return 'tendencia'
    return 'estavel'

class Roteador:
    def __init__(self,path):
        self.graph=GrafoAprendizado(path,'Analista-de-Marketing',TASK)
    def observe(self,case_id,history,actual):
        if not isinstance(case_id,str) or not case_id.strip():raise ValueError('ID técnico obrigatório.')
        actual=list(actual)
        if not actual or len(actual)>7 or any(not math.isfinite(x) or x<0 for x in actual):
            raise ValueError('Resultado agregado inválido.')
        s=state(history); cs=candidates(history,len(actual))
        losses={k:mean(abs(a-b) for a,b in zip(actual,p)) for k,p in cs.items()}
        lo=min(losses.values())
        for k in METHODS:
            self.graph.registrar(s,k,'avaliado_mae',losses[k]<=lo+1e-10,evento_id=f'{TASK}:{case_id}:{k}')
        return losses
    def recommend(self,history,horizon=7):
        s=state(history); cs=candidates(history,horizon); ranks=self.graph.sugerir(s)
        support=sum(row['acertos']+row['erros'] for row in self.graph.arestas(s))/len(METHODS)
        chosen=ranks[0]['acao'] if ranks and support>=8 and ranks[0]['acao'] in cs else 'media7'
        return {'method':chosen,'context':s,'support':int(support),'cold_start':support<8,'values':cs[chosen]}
    def close(self):self.graph.fechar()
