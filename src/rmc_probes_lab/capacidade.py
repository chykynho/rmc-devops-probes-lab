"""Modelo didático de requests de CPU por nó; não executa Kubernetes."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Node:
    name: str
    allocatable_mcpu: int
    occupied_requests_mcpu: int = 0

    def __post_init__(self):
        if not 0 <= self.occupied_requests_mcpu <= self.allocatable_mcpu:
            raise ValueError("Requests ocupados precisam caber no allocatable.")

def schedule(nodes, desired, request_mcpu):
    """First-fit determinístico; atribui request inteiro a um único nó.

    Todos os pods deste workload são realocados a cada cenário independente.
    Outras cargas aparecem apenas em occupied_requests_mcpu. Não modela
    memória, overhead, afinidade, taints, quotas ou scoring do scheduler.
    """
    if desired < 0 or request_mcpu <= 0 or len({n.name for n in nodes}) != len(nodes):
        raise ValueError("Configuração inválida.")
    remaining = {n.name:n.allocatable_mcpu-n.occupied_requests_mcpu for n in nodes}
    assignments = []
    for pod in range(1,desired+1):
        name = next((n.name for n in nodes if remaining[n.name] >= request_mcpu),None)
        if name:
            remaining[name] -= request_mcpu
        assignments.append({"pod":f"pod-{pod:02d}", "node":name,
                            "state":"Agendado" if name else "Pending (modelo)"})
    scheduled = sum(a["node"] is not None for a in assignments)
    return {"desired":desired, "scheduled":scheduled, "pending":desired-scheduled,
            "request_mcpu":request_mcpu, "remaining":remaining,
            "assignments":assignments,
            "limite":"Atribuição simulada; Agendado não significa Running nem Ready."}
