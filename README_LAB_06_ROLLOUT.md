# Lab 06 — RollingUpdate e falha de readiness

**Série:** RMC DevOps / SRE · **Pré-requisitos:** Labs 01–05 · **Ferramentas:** Python 3.12, Jupyter, Matplotlib.

## Problema

Durante um RollingUpdate de um Deployment com 3 réplicas, o novo Pod pode existir sem estar disponível. Qual o efeito do limite `maxUnavailable` sobre a margem para retirar uma réplica antiga?

| Configuração | Nova réplica indisponível | Réplicas disponíveis no modelo após primeira troca |
|---|---|---|
| `replicas=3`, `maxSurge=1`, `maxUnavailable=0` | Sim | 3 |
| `replicas=3`, `maxSurge=1`, `maxUnavailable=1` | Sim | 2 |
| Controle: `maxUnavailable=0` e nova réplica disponível | Não | 3 |

Este é **um modelo didático em Python** de uma troca possível, **não** a execução do controlador de um cluster. Um resultado de duas réplicas disponíveis não comprova SLA ou suficiência de capacidade.

## Executar

No Linux/WSL2 ou no macOS, entre na raiz do repositório e use o ambiente Python do projeto. No Windows, use PowerShell com Python 3.12 e abra o notebook no VS Code. As dependências do repositório estão em `pyproject.toml` (sem `requirements.txt`).

```bash
conda activate devops-probes
python -m pip install .
python -m ipykernel install --user --name devops-probes --display-name "Python 3.12 (devops-probes)"
```

Abra `notebooks/Laboratorio_06_RollingUpdate_Readiness.ipynb` e execute todas as células. O notebook grava `artifacts/rollout_lab06.csv` e `artifacts/rollout_lab06.png` a partir do diretório de execução.

## Explicação

`maxSurge` regula o número adicional de Pods durante a atualização; `maxUnavailable` limita quantos podem ficar indisponíveis. Readiness determina se a nova réplica pode ser considerada pronta para atender. O modelo compara as contagens **3 → 3 → 3** e **3 → 3 → 2**; não reproduz chamadas à API Kubernetes nem o tempo das decisões do controlador. A estratégia de rollout de Deployment e um PDB são mecanismos distintos.

## Verificação

Execute as asserts do notebook e confira as três sequências. A execução de referência acompanha a entrega em `examples/rollout_referencia/`; execute no seu kernel e salve evidência própria antes de publicar resultados como reproduzidos localmente.

## Referências

- https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- https://kubernetes.io/docs/concepts/workloads/pods/disruptions/
- https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
