# ☸️ DevOps / SRE — PDB: manutenção não é falha

![Python](https://img.shields.io/badge/Python-3.12-blue) ![ambiente](https://img.shields.io/badge/Conda-devops--probes-blueviolet) ![tipo](https://img.shields.io/badge/execução-simulação%20local-orange)

> Laboratório 04 — continuação de probes, HPA e capacidade. Três Pods, um orçamento de interrupção e uma falha simulada; sem infraestrutura cloud exigida.

José Francisco Alves dos Santos · RMC AI Labs · Predict. Optimize. Evolve.

## 🧭 Trilha

| Etapa | Objetivo |
|---|---|
| [01 — Probes](notebooks/Laboratorio_Liveness_Readiness_Quedas.ipynb) | Liveness e readiness durante falhas |
| [02 — HPA](notebooks/Laboratorio_HPA_Escalonamento_Didatico.ipynb) | Cálculo didático de réplicas |
| [03 — Capacidade](notebooks/Laboratorio_03_HPA_Requests_Capacidade.ipynb) | Requests e encaixe por nó |
| [04 — PDB](notebooks/Laboratorio_04_PDB_Manutencao_Falhas.ipynb) | Remoção planejada, prontidão e falha involuntária |

## 🎯 O que vamos observar

Um **PodDisruptionBudget (PDB)** limita remoções voluntárias que respeitam a Eviction API. Ele não impede uma falha de nó ou todas as causas de indisponibilidade.

O modelo começa com três Pods Ready e `minAvailable: 2`. A primeira remoção deixa dois prontos; uma segunda remoção, antes de qualquer reposição pronta, é bloqueada. Uma falha involuntária em outro Pod ainda pode deixar apenas um pronto.

## 🧪 Executar no laboratório existente

Use o mesmo [repositório público](https://github.com/chykynho/rmc-devops-probes-lab) e ambiente `devops-probes`. Adicione os arquivos deste laboratório mantendo suas pastas. O README principal, o `pyproject.toml` e os laboratórios anteriores são preservados.

No WSL2, a partir da pasta de trabalho:

```bash
cd ~/PythonProjects/LAB_POSTS/devops/rmc-devops-probes-git
conda activate devops-probes
python --version
python -m pip install .
python -m ipykernel install --user --name devops-probes --display-name "Python 3.12 (devops-probes)"
python -c "import sys; from rmc_probes_lab.disrupcoes import run_demo; assert sys.version_info[:2] == (3, 12); print(sys.executable); print([r['prontos'] for r in run_demo()])"
```

A validação deve imprimir `[3, 2, 2, 1, 2, 3]`. As dependências já estão no `pyproject.toml` 1.1.0 do repositório: `ipykernel` e `matplotlib`. Não é necessário outro ambiente.

**Somente em outra máquina que ainda não tenha esse ambiente**, crie-o antes da ativação:

```bash
conda create -n devops-probes python=3.12 -y
```

Abra o VS Code conectado ao WSL2 Ubuntu. No [notebook do Lab04](notebooks/Laboratorio_04_PDB_Manutencao_Falhas.ipynb), selecione **Python 3.12 (devops-probes)**, execute todas as células e salve. Se o clone estiver em outra pasta, ajuste o caminho do primeiro comando. No macOS, use o VS Code local e Bash.

Se modificar o módulo Python, reinstale com `python -m pip install .` e reinicie o kernel antes de repetir a execução.

## 📈 Modelo e resultados de referência

| Etapa | Evento | Decisão ou efeito | Pods Ready |
|---|---|---|---:|
| 0 | Inicial | P1, P2 e P3 prontos | 3 |
| 1 | Solicitar remoção de P1 | Permitida | 2 |
| 2 | Solicitar remoção de P2, sem reposição pronta | Bloqueada; P2 continua Ready | 2 |
| 3 | Injetar falha involuntária em P3 | A falha não consulta o orçamento | 1 |
| 4 | Marcar reposição de P1 como pronta | Recupera uma posição lógica | 2 |
| 5 | Marcar recuperação/reposição de P3 como pronta | Recupera outra posição lógica | 3 |

![Pods Ready por evento e linha de minAvailable igual a dois](examples/pdb_referencia/pdb_disponibilidade.png)

O eixo horizontal mostra a ordem dos eventos, sem escala de tempo. O cenário não mede latência, requisições HTTP ou SLA.

### Como ler o código

- `BudgetLab` mantém os estados de prontidão e o histórico.
- `request_eviction()` autoriza a remoção de um Pod Ready somente se o número restante for maior ou igual ao mínimo.
- `fail()` injeta uma falha sem consultar esse mínimo.
- `restore()` representa uma reposição/recuperação que já ficou pronta.
- `run_demo()` repete a sequência usada no notebook.

## 📂 Arquivos e evidências

| Arquivo ou pasta | Conteúdo |
|---|---|
| `notebooks/Laboratorio_04_PDB_Manutencao_Falhas.ipynb` | Experimento explicado, código, verificações e gráfico |
| `src/rmc_probes_lab/disrupcoes.py` | Modelo de orçamento, falha e recuperação |
| `examples/pdb_referencia/` | CSV, estados, evidências e gráfico de referência |
| `artifacts/pdb/` | Resultados gerados pela sua execução |

`eventos.csv` registra decisões e contagens; `estados.json` registra cada Pod; `evidencias.json` identifica parâmetros, versões e hashes. Uma nova execução atualiza `artifacts/pdb/`; copie essa pasta antes se quiser preservar os resultados anteriores.

## ⚠️ Modelo e limites

O notebook executa uma simulação local síncrona, com três posições lógicas de Pods e estados Ready controlados. Não executa Kubernetes, probes, drain, scheduler ou controladores. As saídas de referência foram capturadas pela execução sequencial das células Python, sem kernel Jupyter.

O modelo cobre apenas remoção de Pods Ready com mínimo inteiro. Não implementa concorrência, percentuais, múltiplos PDBs, políticas para Pods não saudáveis ou a atualização assíncrona do orçamento real. A margem calculada não é leitura de `status.disruptionsAllowed`.

**Excluir diretamente um Pod contorna o PDB.** Rollouts de Deployment têm controles próprios e não são limitados pelo PDB. Falhas involuntárias também reduzem a margem para novas remoções, embora não possam ser impedidas pelo orçamento.

Os IDs P1 e P3 representam posições lógicas. Reposição não significa recriar um objeto Pod com o mesmo nome. A capacidade para agendar essa reposição é assunto do Lab03; aqui a prontidão é fornecida explicitamente.

## 📚 Fontes

- [Kubernetes — Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Kubernetes — Configurar PodDisruptionBudget](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)

Documentação consultada em 02/11/2026.
