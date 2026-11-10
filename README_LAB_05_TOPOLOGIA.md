# ☸️ DevOps / SRE — Três réplicas no mesmo nó?

![Python](https://img.shields.io/badge/Python-3.12-blue) ![ambiente](https://img.shields.io/badge/Conda-devops--probes-blueviolet) ![tipo](https://img.shields.io/badge/execução-simulação%20local-orange)

> Laboratório 05 — continuação do PDB. Compare distribuições de réplicas e simule a perda de um nó, sem infraestrutura cloud exigida.

José Francisco Alves dos Santos · RMC AI Labs · Predict. Optimize. Evolve.

## 🧭 Trilha

| Etapa | Objetivo |
|---|---|
| [01 — Probes](notebooks/Laboratorio_Liveness_Readiness_Quedas.ipynb) | Liveness e readiness durante falhas |
| [02 — HPA](notebooks/Laboratorio_HPA_Escalonamento_Didatico.ipynb) | Cálculo didático de réplicas |
| [03 — Capacidade](notebooks/Laboratorio_03_HPA_Requests_Capacidade.ipynb) | Requests e encaixe por nó |
| [04 — PDB](notebooks/Laboratorio_04_PDB_Manutencao_Falhas.ipynb) | Remoção planejada e falha involuntária |
| [05 — Topologia](notebooks/Laboratorio_05_Topologia_Falha_No.ipynb) | Localização das réplicas e impacto da perda de um nó |

## 🎯 O que vamos observar

O PDB limita remoções voluntárias que respeitam a Eviction API. Neste laboratório, investigamos outro aspecto: **quantas réplicas compartilham o nó que falhou?**

Os dois cenários têm três nós, 2000m de CPU alocável por nó e três Pods com request de 500m. A distribuição muda: `[3, 0, 0]` e `[1, 1, 1]`. A concentração é uma entrada sintética de risco, não o comportamento padrão atribuído ao scheduler Kubernetes.

## 🧪 Executar no laboratório existente

Repositório: [chykynho/rmc-devops-probes-lab](https://github.com/chykynho/rmc-devops-probes-lab).

Adicione os arquivos mantendo as pastas. Preserve o README principal, o `pyproject.toml` e os laboratórios anteriores. Use o ambiente existente `devops-probes`; as dependências continuam sendo as já declaradas no projeto.

| Plataforma | Como abrir o laboratório |
|---|---|
| Windows nativo | Abra seu clone local no VS Code e use o terminal PowerShell com Conda disponível |
| macOS | Abra seu clone local no VS Code e use Bash com Conda disponível |
| Linux / WSL2 | Abra o clone no VS Code; no WSL2, conecte a janela ao Ubuntu e use Bash |

No computador do autor, a pasta WSL2 confirmada é:

```bash
cd ~/PythonProjects/LAB_POSTS/devops/rmc-devops-probes-git
```

No Windows nativo e macOS, use a raiz do clone que já existe nessa plataforma, onde está `pyproject.toml`. **Os comandos seguintes são os mesmos nas três plataformas:**

```bash
conda activate devops-probes
python --version
python -m pip install .
python -m ipykernel install --user --name devops-probes --display-name "Python 3.12 (devops-probes)"
python -c "import sys; from rmc_probes_lab.topologia import run_demo; assert sys.version_info[:2] == (3, 12); print(sys.executable); print([r['restantes'] for r in run_demo()])"
```

Resultado da validação: `[0, 2]`.

**Somente se o ambiente não existir nessa máquina**, crie-o antes da ativação:

```bash
conda create -n devops-probes python=3.12 -y
```

Abra o [notebook do Lab05](notebooks/Laboratorio_05_Topologia_Falha_No.ipynb), selecione **Python 3.12 (devops-probes)**, execute todas as células e salve. Se mudar o módulo `topologia.py`, repita `python -m pip install .` e reinicie o kernel.

## 📊 Distribuição antes da falha

![Distribuição inicial dos três Pods entre os nós](examples/topologia_referencia/distribuicao_replicas.png)

Na concentração, os requests somam `3 × 500m = 1500m`, dentro dos 2000m do primeiro nó. O cenário não força uma alocação que violaria a capacidade informada.

## 📉 Resultados de referência

| Distribuição | Antes | Nó perdido | Afetadas | Restantes |
|---|---:|---|---:|---:|
| Concentradas: 3 no primeiro nó | 3 | no-01 | 3 | 0 |
| Distribuídas: 1 em cada nó | 3 | no-01 | 1 | 2 |

![Impacto da perda do mesmo nó nos dois cenários](examples/topologia_referencia/impacto_falha_no.png)

O notebook também repete a falha para cada nó, um de cada vez. No cenário concentrado, os resultados são `[0, 3, 3]`; no distribuído, `[2, 2, 2]`. O pior caso é zero versus duas réplicas restantes. Não são três falhas simultâneas.

## 💻 Como o código funciona

`validate_placement()` confere nós conhecidos e requests dentro da capacidade. `simulate_node_loss()` identifica os Pods associados ao nó falho e conta os demais. `run_demo()` executa as duas distribuições sob a mesma falha.

As alocações são entradas explícitas; o módulo não implementa um scheduler. O notebook mostra a função usada, imprime as alocações e gera os gráficos a partir dos resultados.

## ☸️ Relação com Kubernetes

O notebook apresenta um fragmento de `topologySpreadConstraints` com `maxSkew: 1`, domínio `kubernetes.io/hostname`, `DoNotSchedule` e seletor `app: rmc-demo`. Ele serve para estudar uma restrição explícita de agendamento de novos Pods; não é aplicado pelo laboratório.

Essa configuração não redistribui automaticamente os Pods existentes. Pode deixar um novo Pod Pending se não houver opção que satisfaça as restrições. Distribuição entre nós também não garante distribuição entre zonas.

## 📂 Arquivos e evidências

| Arquivo ou pasta | Conteúdo |
|---|---|
| `notebooks/Laboratorio_05_Topologia_Falha_No.ipynb` | Experimento explicado, função, saídas e dois gráficos |
| `src/rmc_probes_lab/topologia.py` | Validação das alocações e cálculo do impacto |
| `examples/topologia_referencia/` | CSV, alocações, evidências e gráficos de referência |
| `artifacts/topologia/` | Resultados da sua execução |

`resultados.csv` contém as contagens; `alocacoes.json` permite verificar cada Pod; `evidencias.json` registra parâmetros, versões, falhas independentes e hashes. Uma nova execução substitui os arquivos em `artifacts/topologia/`; copie essa pasta antes se quiser preservar uma execução anterior.

## ⚠️ Modelo e limites

Simulação local com alocações sintéticas e falhas injetadas, sem cluster, scheduler, probes ou HTTP. Os Pods nos nós não afetados continuam prontos por hipótese. A referência foi obtida pela execução sequencial das células Python, sem kernel Jupyter.

Não simulamos detecção da falha, reescalonamento, reposição, zonas, storage, rede ou limites de throughput. Duas réplicas restantes não comprovam capacidade para atender a carga, nem disponibilidade do serviço ou SLA.

## 📚 Fontes

- [Kubernetes — Pod Topology Spread Constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [Kubernetes — Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)

Documentação consultada em 10/11/2026.
