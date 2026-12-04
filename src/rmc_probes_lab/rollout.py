"""Modelo didático de primeira troca em RollingUpdate (não executa Kubernetes)."""
from dataclasses import asdict, dataclass
import math

@dataclass(frozen=True)
class Etapa:
    cenario: str
    etapa: str
    antigas_disponiveis: int
    novas_disponiveis: int
    disponiveis: int
    minimo_disponivel: int
    pods_totais: int

def simular(max_unavailable: int, nova_pronta: bool = False, replicas: int = 3, max_surge: int = 1):
    """Exemplo restrito: cria uma nova réplica e avalia uma única remoção antiga."""
    if max_unavailable not in (0, 1) or replicas != 3 or max_surge != 1:
        raise ValueError("Este laboratório modela somente replicas=3, maxSurge=1 e maxUnavailable=0/1")
    minimo = replicas - max_unavailable
    titulo = f"maxUnavailable={max_unavailable}, nova_pronta={nova_pronta}"
    linhas = [Etapa(titulo,"Antes",3,0,3,minimo,3)]
    linhas.append(Etapa(titulo,"Novo Pod criado",3,int(nova_pronta),3+int(nova_pronta),minimo,4))
    # A condição é apenas uma verificação da margem numérica; não representa decisão real do controlador.
    pode_retirar = linhas[-1].disponiveis - 1 >= minimo
    antigas = 2 if pode_retirar else 3
    total = 3 if pode_retirar else 4
    linhas.append(Etapa(titulo,"Primeira troca",antigas,int(nova_pronta),antigas+int(nova_pronta),minimo,total))
    return [asdict(x) for x in linhas], pode_retirar
