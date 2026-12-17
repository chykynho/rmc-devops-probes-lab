# DevOps — Lab 07: Startup Probes

José Francisco Alves dos Santos · RMC AI LABS

**Pergunta:** Por que a aplicação reinicia antes de terminar de subir?

## Dados e método

Simulação didática e YAML de uma aplicação HTTP que aguarda 30 segundos para iniciar. Não são métricas de produção.

Modelo discreto: primeira tentativa em t=0; sem startup, liveness com período de 2 s e 3 falhas; com startup, período de 5 s e 12 falhas. O primeiro sucesso termina a simulação. Ready representa esse sucesso no modelo, não todo o ciclo de condições do Pod. Liveness e readiness reais aguardam o sucesso da startup. A janela nominal 5 × 12 = 60 s é referência, não garantia de tempo exato. Não se modelam timeout, jitter, backoff, encerramento ou agendamento do kubelet.

## Organização

| Arquivo/pasta | Uso |
|---|---|
| notebooks/Laboratorio_07_Startup_Probes.ipynb | Notebook comentado |
| src/rmc_probes_lab/startup.py | Implementação do laboratório |
| artifacts/startup_lab07/ | Resultados de uma execução |
| examples/startup_referencia/ | Evidências de referência |

## Execução no P16 — Windows com WSL2 Ubuntu

Máquina: P16. Sistema: Ubuntu-Externo/WSL. Terminal: Bash, usuário francisco. Ambiente Conda: devops-probes, Python 3.12. Diretório de trabalho: ~/PythonProjects/LAB_POSTS/devops/rmc-devops-probes-git.

```bash
cd ~/PythonProjects/LAB_POSTS/devops/rmc-devops-probes-git
conda activate devops-probes
python -m rmc_probes_lab.startup
```

## Execução no macOS

Máquina: Mac. Sistema: macOS. Terminal: Bash/Zsh. Ambiente Conda da série: devops-probes, Python 3.12, previamente configurado. Diretório de trabalho: raiz do clone deste projeto, aberta no terminal.

```bash
conda activate devops-probes
python -m rmc_probes_lab.startup
```

## Execução no Windows nativo

Máquina: computador Windows. Terminal: PowerShell. Ambiente Conda da série: devops-probes, Python 3.12, previamente configurado. Diretório de trabalho: raiz do clone deste projeto, aberta no terminal.

```powershell
conda activate devops-probes
python -m rmc_probes_lab.startup
```

As dependências estão exclusivamente no pyproject.toml de raiz do projeto. Para instalar, execute `python -m pip install .` nesse diretório, com o ambiente da série ativo. O notebook pode ser aberto pelo VS Code com a extensão Jupyter.

No VS Code, abra o notebook indicado e selecione Python (devops-probes). Execute Restart Kernel and Run All. A implementação não depende de caminhos fixos da máquina onde os resultados de referência foram produzidos.

## Evidências de referência

Com início em 30 s: Restart sem startup, Ready com startup. Com início em 90 s: Restart também com startup. No modelo t=0, a liveness falha em 0, 2 e 4 s; a startup chega à 12ª falha em 55 s. Esses instantes são propriedades da simulação, não previsões do kubelet.

## Limites

Modelo executado; experimento em cluster pendente. Não apresentar resultados simulados como medição Kubernetes real.

## Exercício e continuidade

Teste início em 55 e 56 segundos. Explique a mudança usando a hipótese de primeira probe em t=0. Em cluster, registre eventos e tempos observados sem assumir essa agenda.

Lab08 — Graceful Shutdown: encerrar sem abandonar requisições.

Referência técnica: https://kubernetes.io/docs/concepts/workloads/pods/probes/

## Experimento opcional em Kubernetes

Máquina: computador com kubectl e um cluster descartável. Sistema: Linux/WSL, macOS ou Windows. Terminal: Bash/Zsh ou PowerShell. Ambiente Python: nenhum necessário para kubectl. Diretório: raiz do repositório DevOps. Esta etapa não é executada pelo notebook ou instalador.

```text
kubectl config current-context
kubectl apply -f examples/startup_referencia/kubernetes/deployment.yaml
kubectl get pods -n rmc-lab07 -w
```

Depois de observar eventos e reinícios, interrompa o acompanhamento com Ctrl+C. Registre o Pod antes do patch: a mudança do template cria um novo Pod.

```text
kubectl describe pods -n rmc-lab07
kubectl patch deployment startup-demo -n rmc-lab07 --patch-file examples/startup_referencia/kubernetes/startup-patch.yaml
kubectl rollout status deployment/startup-demo -n rmc-lab07 --timeout=180s
kubectl get pods -n rmc-lab07
kubectl describe pods -n rmc-lab07
```

A imagem python:3.12-slim é uma tag mutável; registre o digest resolvido e a versão do cluster ao comparar execuções. As probes usam a raiz HTTP apenas para simplificar o exemplo. Após guardar evidências, remova somente o namespace dedicado criado por este exemplo:

```text
kubectl delete namespace rmc-lab07
```
