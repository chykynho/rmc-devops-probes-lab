# ☸️ DevOps / SRE — HPA: das réplicas à capacidade de agendamento

![Python](https://img.shields.io/badge/Python-3.12-blue) ![ambiente](https://img.shields.io/badge/Conda-devops--probes-blueviolet) ![tipo](https://img.shields.io/badge/execução-simulação%20local-orange)

> Laboratório 03 — continuação de probes e HPA. Cenários sintéticos de requests de CPU e capacidade por nó; sem infraestrutura cloud exigida.

José Francisco Alves dos Santos · RMC AI Labs · Predict. Optimize. Evolve.

## 🧭 Trilha

| Etapa | Objetivo |
|---|---|
| [01 — Probes](notebooks/Laboratorio_Liveness_Readiness_Quedas.ipynb) | Liveness e readiness durante falhas |
| [02 — HPA](notebooks/Laboratorio_HPA_Escalonamento_Didatico.ipynb) | Cálculo didático de réplicas sob variações de CPU |
| [03 — Capacidade](notebooks/Laboratorio_03_HPA_Requests_Capacidade.ipynb) | Requests de CPU, encaixe por nó e réplicas pendentes |

## 🎯 O que vamos observar

Seis réplicas desejadas não garantem espaço para seis Pods. Neste exercício, cada Pod solicita **500m de CPU** e cada nó oferece **1000m de CPU alocável**. Com dois nós, cabem quatro Pods; dois permanecem pendentes no modelo.

`1000m` equivale a uma unidade de CPU. O request representa a CPU solicitada para o agendamento, não uma medição de uso instantâneo.

## 🧪 Executar no laboratório existente

Use o repositório [rmc-devops-probes-lab](https://github.com/chykynho/rmc-devops-probes-lab) e o ambiente Conda `devops-probes` já existente. Os comandos abaixo partem da pasta do clone no WSL2:

```bash
cd ~/PythonProjects/LAB_POSTS/devops/rmc-devops-probes-git
conda activate devops-probes
python --version
python -m pip install .
python -m ipykernel install --user --name devops-probes --display-name "Python 3.12 (devops-probes)"
python -c "import sys; from rmc_probes_lab.capacidade import schedule; assert sys.version_info[:2] == (3, 12); print(sys.executable); print('Ambiente e importação OK')"
```

Se o clone estiver em outro local, ajuste apenas o caminho do primeiro comando. As dependências estão no `pyproject.toml` da versão 1.1.0 do projeto.

**Somente em uma máquina que ainda não tenha esse ambiente**, crie-o antes da ativação:

```bash
conda create -n devops-probes python=3.12 -y
```

No VS Code conectado ao WSL2 Ubuntu, abra [o notebook do Lab03](notebooks/Laboratorio_03_HPA_Requests_Capacidade.ipynb), selecione o kernel **Python 3.12 (devops-probes)**, execute todas as células e salve. No macOS, use o VS Code local e o caminho do seu clone.

Ao modificar `src/rmc_probes_lab/capacidade.py`, repita `python -m pip install .` e reinicie o kernel antes de executar o notebook novamente.

## 📈 Modelo e resultados de referência

O código tenta encaixar cada Pod no primeiro nó com CPU disponível suficiente, uma regra didática chamada *first-fit*. Cada cenário começa de forma independente.

| Cenário | Nós de 1000m | Request por Pod | Desejadas | Agendadas | Pendentes |
|---|---:|---:|---:|---:|---:|
| Inicial | 2 | 500m | 2 | 2 | 0 |
| Expansão solicitada | 2 | 500m | 6 | 4 | 2 |
| Capacidade adicional | 3 | 500m | 6 | 6 | 0 |

![Réplicas desejadas, agendadas e pendentes na execução de referência](examples/capacidade_referencia/capacidade_replicas.png)

O notebook também demonstra **fragmentação**: dois nós com 400m livres cada somam 800m, mas nenhum acomoda um Pod que solicita 500m. O Pod precisa caber em um único nó.

### Limites da demonstração

- As réplicas desejadas são entradas do modelo; esta etapa não recalcula o HPA.
- Adicionar o terceiro nó é uma alteração de parâmetro, sem provisionamento automático.
- Agendado significa que o request coube no nó. Não demonstra contêiner iniciado, Pod Running ou Ready.
- O modelo considera apenas requests de CPU. Não reproduz o scheduler completo, memória, afinidade, taints, preempção ou limits.
- A execução é uma simulação local com parâmetros sintéticos, sem Kubernetes ou Karpenter ativos.

## 📂 Arquivos e evidências

| Arquivo ou pasta | Conteúdo |
|---|---|
| `notebooks/Laboratorio_03_HPA_Requests_Capacidade.ipynb` | Explicação, execução e visualização dos cenários |
| `src/rmc_probes_lab/capacidade.py` | Modelo de nós e função de agendamento |
| `examples/capacidade_referencia/` | Resultados e gráfico da execução de referência |
| `artifacts/capacidade/` | Resultados gerados ao executar o notebook |

As saídas são `resultados.csv`, `alocacoes.json`, `evidencias.json` e `capacidade_replicas.png`. Compare as contagens com a tabela e confira as atribuições por nó. Uma nova execução substitui as saídas em `artifacts/capacidade/`; copie essa pasta se quiser preservar uma execução anterior.

## 🔎 Relação com Kubernetes

Em um cluster autorizado, os eventos ajudam a investigar Pods Pending. Ajuste o contexto e o namespace antes de consultar:

```bash
kubectl get pods
kubectl describe pod NOME_DO_POD
kubectl describe nodes
```

Substitua `NOME_DO_POD` pelo nome observado. Esses comandos são uma referência de diagnóstico e não são executados pelo notebook. `Insufficient cpu` é uma possibilidade; memória e restrições de agendamento também podem impedir o encaixe.

## 📚 Fontes

- [Kubernetes — Requests, limits e recursos dos contêineres](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Kubernetes — Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Kubernetes — Diagnóstico de Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
