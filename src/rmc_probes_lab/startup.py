"""Lab07: modelo discreto de inicialização e probes; não executa Kubernetes."""
import argparse
import csv
import json
import math
from pathlib import Path


def simular(inicio, startup=False, limite=120):
    """Primeira tentativa em t=0. Sucesso em t >= inicio; para na decisão inicial.

    Ready é o rótulo de sucesso no modelo, não uma condição medida de um Pod.
    Período/limiar: liveness 2s/3 falhas, startup 5s/12 falhas.
    """
    if isinstance(inicio,bool) or not isinstance(inicio,(int,float)) or not math.isfinite(inicio) or inicio < 0:
        raise ValueError('Tempo de início deve ser finito e não negativo.')
    if not isinstance(startup,bool):
        raise ValueError('startup deve ser True ou False.')
    if isinstance(limite,bool) or not isinstance(limite,int) or limite < 0:
        raise ValueError('limite deve ser inteiro não negativo.')
    periodo,falhas_max=(5,12) if startup else (2,3)
    falhas=0;eventos=[]
    for t in range(0,limite+1,periodo):
        passou=t>=inicio
        eventos.append({'segundo':t,'probe':'startup' if startup else 'liveness','resultado':'sucesso' if passou else 'falha'})
        if passou:
            return {'inicio_s':inicio,'startup_probe':startup,'estado_modelo':'Ready','evento_s':t,'tentativas':eventos}
        falhas+=1
        if falhas==falhas_max:
            return {'inicio_s':inicio,'startup_probe':startup,'estado_modelo':'Restart','evento_s':t,'tentativas':eventos}
    raise ValueError('Horizonte insuficiente para uma decisão no modelo.')


def verificar_modelo():
    """Verifica o caso central, a fronteira temporal e a sequência de falhas."""
    assert simular(30,False)['evento_s']==4
    assert simular(30,True)['evento_s']==30
    assert simular(30,False)['estado_modelo']=='Restart'
    assert simular(30,True)['estado_modelo']=='Ready'
    assert simular(90,True)['estado_modelo']=='Restart'
    assert simular(55,True)['estado_modelo']=='Ready'
    assert simular(56,True)['estado_modelo']=='Restart'
    assert [x['segundo'] for x in simular(30,False)['tentativas']]==[0,2,4]
    for invalido in (-1,float('nan'),float('inf'),True):
        try:simular(invalido)
        except ValueError:pass
        else:raise AssertionError('Entrada inválida aceita')
    return True


def executar(saida='artifacts/startup_lab07'):
    """Calcula oito cenários e grava evidências somente na pasta informada."""
    verificar_modelo()
    out=Path(saida);out.mkdir(parents=True,exist_ok=True)
    casos=[simular(t,s) for t in (4,15,30,90) for s in (False,True)]
    linhas=[{k:v for k,v in c.items() if k!='tentativas'} for c in casos]
    with (out/'comparacao.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(linhas[0]));writer.writeheader();writer.writerows(linhas)
    (out/'eventos.json').write_text(json.dumps(casos,ensure_ascii=False,indent=2),encoding='utf-8')
    indicadores={'tipo':'simulação discreta, sem cluster','inicio_aplicacao_s':30,'sem_startup':'Restart','com_startup':'Ready','janela_nominal_s':60,'primeira_tentativa_modelo_s':0,'restart_liveness_modelo_s':4,'ultimo_fracasso_startup_modelo_s':55}
    (out/'indicadores.json').write_text(json.dumps(indicadores,ensure_ascii=False,indent=2),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(9,4))
    for i,c in enumerate(casos):ax.scatter(c['evento_s'],i,color='#06b6c9' if c['estado_modelo']=='Ready' else '#f07565',s=100)
    ax.set_yticks(range(len(casos)),[f"início {c['inicio_s']}s | startup {c['startup_probe']} | {c['estado_modelo']}" for c in casos])
    ax.set_xlabel('Segundo do evento no modelo (primeira tentativa em t=0)')
    ax.set_title('Modelo discreto: tempo de inicialização e probes');fig.tight_layout();fig.savefig(out/'comparacao.png',dpi=170);plt.close(fig)
    print(json.dumps(indicadores,ensure_ascii=False,indent=2))
    return indicadores


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida',default='artifacts/startup_lab07')
    executar(parser.parse_args().saida)
