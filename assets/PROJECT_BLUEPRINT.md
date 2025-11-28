# NoteTree: Project Blueprint

## 1. Visão e Filosofia

Esta seção articula os princípios fundamentais que norteiam o projeto NoteTree, indo além da implementação técnica para capturar a visão de longo prazo.

### 1.1. Contexto como Produto, Software como Infraestrutura

A premissa central é tratar o **contexto** — a informação, as regras de negócio, os dados de entrada e os resultados desejados — como o verdadeiro **produto**. O software, os agentes e os modelos de IA são a **infraestrutura** que opera sobre esse produto.

Isso implica que a lógica de negócios e a inteligência da solução residem em "artefatos de contexto" versionáveis e auditáveis, e não em código monolítico. A infraestrutura de software (agentes, orquestradores) torna-se um *commodity* que pode ser atualizado ou substituído sem destruir o valor do produto-contexto.

### 1.2. Autômatos de Informação: Aprendizado Contínuo

O objetivo não é criar agentes que "acertam" na primeira tentativa, mas sim **autômatos de informação** que operam em um ciclo perpétuo de hipótese, teste e aprendizado. A certeza é substituída pela probabilidade e pela melhor hipótese atual.

A filosofia é: "Não sei, mas com base no contexto atual, esta é a minha melhor tentativa. Aqui está o resultado e a minha nova hipótese." Cada execução é uma oportunidade de aprendizado, e o erro é um resultado esperado e valioso.

### 1.3. O Ciclo de Correção de Erros por Pares

A robustez do sistema emerge da interação entre autômatos. Inspirado em sistemas biológicos e processos de revisão por pares, o modelo prevê:

*   **Agentes Especialistas:** Focados em tarefas específicas (e.g., gerar código, analisar dados).
*   **Agentes de Validação (Pares):** Agentes idênticos ou genéricos que recebem o resultado do especialista e tentam encontrar falhas, inconsistências ou falsos positivos.
*   **Ciclo de Feedback:** O feedback do validador é reincorporado ao contexto, forçando o especialista a refinar sua próxima tentativa.

Este processo visa eliminar falsos positivos e aproximar-se iterativamente de uma solução mais correta, sem nunca declarar uma "verdade" absoluta.

---

## 2. Arquitetura da Plataforma NoteTree

A arquitetura é projetada para ser modular, flexível e escalável, suportando a filosofia de "contexto como produto".

### 2.1. Visão Geral

A plataforma é composta por camadas distintas que se comunicam via APIs, permitindo que cada componente evolua de forma independente.

<p align="center">
  <img src="./architecture_diagram.svg" alt="Diagrama da Arquitetura" width="800">
</p>

### 2.2. Camadas da Arquitetura

*   **Camada de Usuários e Interação:** Onde os diferentes perfis (desenvolvedores, arquitetos de fluxo, clientes) interagem com a plataforma.
*   **Camada de Orquestração e Integração (O "Studio"):** Onde os workflows são desenhados, os sistemas são conectados e os serviços são expostos.
*   **Camada de Agentes Especialistas (O "Motor"):** Onde equipes de agentes de IA executam tarefas complexas como microserviços.
*   **Camada de Inferência:** Onde os Modelos de Linguagem (LLMs) são efetivamente executados.

### 2.3. Pilha de Tecnologia Decidida

*   **Interface (HCI):** **Aider (CLI)** para interação direta com o código, agnóstico de IDE.
*   **Orquestração (Studio):** **n8n (Auto-Hospedado)** para a criação visual de workflows e integração com sistemas externos.
*   **Agentes (Motor):** **CrewAI** para definir equipes de agentes, encapsulados em microserviços com **FastAPI**.
*   **Inferência (LLM Engine):** **APIs Públicas (Híbridas)**, com uma estratégia de cascata de modelos (e.g., Gemini Flash para tarefas simples, GPT-4o para tarefas complexas) para otimizar custos e performance.
*   **Ambiente:** **Docker e Docker Compose** para garantir consistência e reprodutibilidade.

---

## 3. Modelo Operacional

Esta seção descreve como a plataforma funcionará na prática, definindo os papéis dos usuários e o ciclo de vida de um serviço.

### 3.1. Perfis de Usuário e Seus Papéis

*   **Arquiteto de Fluxo / Analista de Negócios:** Usa a interface visual do **n8n** para entender as necessidades do cliente, desenhar o fluxo de trabalho de alto nível e conectar os "motores" de agentes necessários para resolver o problema.
*   **Desenvolvedor / Tech Lead:** Usa **CrewAI** e **Python** para construir, treinar e manter as equipes de agentes especialistas. Expõe essas equipes como APIs seguras e versionadas para serem consumidas pelo n8n.
*   **Cliente Final:** Interage com o serviço final através de uma API, um webhook, um formulário web ou outra interface exposta pelo n8n.

### 3.2. O Ciclo de Vida de um Serviço de Automação

1.  **Definição:** O Analista de Negócios mapeia o problema do cliente e desenha o esqueleto do workflow no n8n.
2.  **Desenvolvimento:** O Desenvolvedor cria (ou reutiliza) uma equipe de agentes em CrewAI para a tarefa central e a publica como um endpoint da API do "Agent Motor".
3.  **Integração:** O Arquiteto de Fluxo conecta o workflow do n8n ao novo endpoint da API.
4.  **Venda/Disponibilização:** O workflow completo é ativado e exposto como um serviço para o cliente.
5.  **Manutenção e Evolução:** O "produto-contexto" (as configurações no n8n, os prompts no CrewAI) é iterado e melhorado. O "software-infra" (versões do n8n, CrewAI, modelos LLM) pode ser atualizado de forma independente.

---

## 4. Roadmap de Desenvolvimento

Este roadmap define os próximos passos para transformar a visão em realidade.

### 4.1. Fase 1: Prova de Conceito (✅ Concluída)

*   **Objetivo:** Validar a arquitetura do motor de agentes.
*   **Entregáveis:**
    *   Serviço FastAPI com um endpoint.
    *   Equipe CrewAI funcional usando um LLM (Gemini Flash).
    *   Ambiente de desenvolvimento containerizado com Docker.

### 4.2. Fase 2: Integração e Primeiros Serviços

*   **Objetivo:** Validar a interação entre o "Studio" e o "Motor".
*   **Entregáveis:**
    *   Instância do n8n (via Docker Compose) se comunicando com a API do Agent Motor.
    *   Um workflow simples no n8n que chama a equipe de agentes e processa o resultado.
    *   Documentação clara sobre como criar e expor um novo serviço.

### 4.3. Fase 3: Catálogo de Agentes e "Lojinha"

*   **Objetivo:** Criar um sistema para gerenciar e reutilizar agentes e expor os serviços de forma organizada.
*   **Entregáveis:**
    *   Um "catálogo" de equipes de agentes pré-construídas (e.g., "Analisador de Código", "Gerador de Relatórios", "Tradutor Técnico").
    *   Uma interface simples (pode ser uma página no n8n ou um frontend básico) que funcione como uma "lojinha" para ativar ou contratar os serviços de automação.

### 4.4. Fase 4: Implementação do Ciclo de Correção

*   **Objetivo:** Implementar a filosofia de correção por pares.
*   **Entregáveis:**
    *   Um novo tipo de agente "Validador" no CrewAI.
    *   Um processo de orquestração (pode ser no CrewAI ou no n8n) que implemente o ciclo: `Especialista -> Validador -> Feedback -> Especialista (refinado)`.
    *   Métricas para rastrear a taxa de erro e o refinamento das soluções ao longo do tempo.

---

## 5. Apêndice Técnico

### 5.1. Detalhes da Estratégia de Inferência

*   **Cascata de Modelos:**
    *   **Nível 1 (Gatekeeper/Roteador):** Modelos de baixo custo e alta velocidade (Google Gemini 1.5 Flash, Claude 3 Haiku) para tarefas de classificação, roteamento e validação de entrada. Custo-alvo: ~$0.50 - $1.50 / Mtk.
    *   **Nível 2 (Especialista):** Modelos de ponta (GPT-4o, Claude 3 Sonnet/Opus) para tarefas que exigem raciocínio complexo, geração de código ou análise profunda. Custo-alvo: ~$10.00 - $20.00 / Mtk.
*   **Nuvem Híbrida:** Para clientes corporativos com exigências de privacidade, usar Azure OpenAI ou AWS Bedrock, repassando o custo premium.

### 5.2. Ambiente de Desenvolvimento (Docker)

*   O ambiente é gerenciado via `docker-compose.yml`, que orquestra os contêineres para:
    *   O serviço do `agent_motor`.
    *   A instância do `n8n`.
    *   Um banco de dados `PostgreSQL` para o n8n.
*   **Vantagens:** Consistência, isolamento, facilidade de onboarding e portabilidade para produção.
*   **Desvantagens:** Curva de aprendizado inicial e abstração do fluxo de trabalho.
