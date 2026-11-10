"""Impacto da perda de um nó em duas distribuições controladas de Pods.

Não é um scheduler: as alocações são entradas sintéticas explícitas.
"""
from collections import Counter


def validate_placement(placements, nodes_mcpu, request_mcpu):
    """Confere nós conhecidos e requests dentro da capacidade informada."""
    if not placements or not nodes_mcpu:
        raise ValueError("Informe Pods e nós.")
    if type(request_mcpu) is not int or request_mcpu <= 0:
        raise ValueError("O request deve ser um inteiro positivo em millicores.")
    if any(type(cpu) is not int or cpu < 0 for cpu in nodes_mcpu.values()):
        raise ValueError("A capacidade deve ser inteira e não negativa.")
    if set(placements.values()) - set(nodes_mcpu):
        raise ValueError("Há um Pod associado a um nó desconhecido.")
    counts = Counter(placements.values())
    if any(counts[node] * request_mcpu > cpu for node, cpu in nodes_mcpu.items()):
        raise ValueError("Os requests excedem a capacidade de um nó.")
    return {node: counts[node] for node in nodes_mcpu}


def simulate_node_loss(placements, failed_node):
    """Marca como afetados somente os Pods associados ao nó que falhou."""
    lost = [pod for pod, node in placements.items() if node == failed_node]
    survivors = [pod for pod, node in placements.items() if node != failed_node]
    return {
        "no_falho": failed_node, "antes": len(placements),
        "afetados": len(lost), "restantes": len(survivors),
        "pods_afetados": lost, "pods_restantes": survivors,
    }


def run_demo(failed_node="no-01"):
    """Três nós elegíveis, três Pods e a mesma falha nos dois cenários."""
    nodes = {"no-01": 2000, "no-02": 2000, "no-03": 2000}
    if failed_node not in nodes:
        raise ValueError("O nó da falha deve pertencer ao cenário.")
    scenarios = {
        "Concentradas": {"P1": "no-01", "P2": "no-01", "P3": "no-01"},
        "Distribuídas": {"P1": "no-01", "P2": "no-02", "P3": "no-03"},
    }
    results = []
    for name, placements in scenarios.items():
        counts = validate_placement(placements, nodes, request_mcpu=500)
        result = simulate_node_loss(placements, failed_node)
        result.update({"cenario": name, "alocacoes": dict(placements),
                       "pods_por_no": counts, "request_mcpu": 500,
                       "allocatable_mcpu": dict(nodes)})
        results.append(result)
    return results
