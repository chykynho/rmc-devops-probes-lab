"""Modelo didático de PDB para Pods Ready e minAvailable inteiro.

Não chama Kubernetes: aplica uma regra síncrona e simplificada a cada evento.
"""
from dataclasses import dataclass, field


@dataclass
class BudgetLab:
    """Mantém o estado dos Pods e registra decisões do experimento."""

    pods: dict[str, bool]
    min_available: int = 2
    history: list[dict] = field(default_factory=list, init=False)

    def __post_init__(self):
        if not self.pods or any(type(v) is not bool for v in self.pods.values()):
            raise ValueError("Informe Pods com estado booleano de prontidão.")
        if type(self.min_available) is not int or not 0 <= self.min_available <= len(self.pods):
            raise ValueError("min_available deve ser inteiro entre zero e o total de Pods.")
        self.pods = dict(self.pods)

    @property
    def ready(self):
        return sum(self.pods.values())

    @property
    def allowance(self):
        """Margem didática; não é leitura de status.disruptionsAllowed real."""
        return max(0, self.ready - self.min_available)

    def snapshot(self, event, result, target=""):
        row = {
            "etapa": len(self.history), "evento": event, "alvo": target,
            "decisao": result, "prontos": self.ready,
            "min_available": self.min_available, "margem_modelo": self.allowance,
            "pods": dict(self.pods),
        }
        self.history.append(row)
        return dict(row, pods=dict(row["pods"]))

    def request_eviction(self, pod):
        """Só modela remoção de Pod Ready respeitando o orçamento."""
        if not self.pods[pod]:
            raise ValueError("O modelo de eviction cobre apenas Pods Ready.")
        allowed = self.ready - 1 >= self.min_available
        if allowed:
            self.pods[pod] = False
        return self.snapshot("Eviction solicitada", "permitida" if allowed else "bloqueada", pod)

    def fail(self, pod):
        """Injeta falha involuntária sem consultar o orçamento."""
        if not self.pods[pod]:
            raise ValueError("Escolha um Pod Ready para injetar a falha.")
        self.pods[pod] = False
        return self.snapshot("Falha involuntária", "falha simulada", pod)

    def restore(self, pod):
        """Marca reposição/recuperação pronta; sem simular controlador ou tempo."""
        if self.pods[pod]:
            raise ValueError("O Pod já está Ready.")
        self.pods[pod] = True
        return self.snapshot("Reposição pronta", "recuperada", pod)


def run_demo():
    """Sequência antes de qualquer reposição: permite, bloqueia e injeta falha."""
    lab = BudgetLab({"P1": True, "P2": True, "P3": True}, min_available=2)
    lab.snapshot("Inicial", "3 Pods Ready")
    lab.request_eviction("P1")
    lab.request_eviction("P2")
    lab.fail("P3")
    lab.restore("P1")
    lab.restore("P3")
    return lab.history
