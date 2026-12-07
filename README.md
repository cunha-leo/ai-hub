# UpexFlow AI Hub

> **Infraestrutura de acesso seguro, execução remota e integração de ferramentas de inteligência artificial.**

**Linux VPS · Docker · EasyPanel · Traefik · Authelia · 2FA · DeepSeek Harness · Git**

[Arquitetura](#arquitetura) · [Ambientes](#tecnologias-e-ambientes) · [Benefícios](#capacidades-e-benefícios) · [Documentação](#documentação-técnica)

O AI Hub é uma fundação de infraestrutura do ecossistema UpexFlow. Seu primeiro serviço é o DeepSeek Harness (dsh), uma interface de agente executada em servidor remoto, protegida por autenticação de dois fatores e conectada a modelos de IA por API.

A VPS hospeda a interface, execução e armazenamento de sessão; a inferência do modelo ocorre no provedor externo. Não se trata de hospedar o modelo DeepSeek localmente nem de um modelo de IA desenvolvido do zero.

## Arquitetura

```mermaid
flowchart TB
    U["Usuário / navegador"] -->|HTTPS| T["Traefik • proxy reverso"]
    T -->|Verificar acesso| A["Authelia • autenticação e 2FA"]
    A -->|Acesso autorizado| T
    T -->|HTTP / WebSocket| D["DeepSeek Harness"]
    D <--> V[("Volume persistente")]
    D -->|API HTTPS| M["Modelo de IA • provedor externo"]
    subgraph H["VPS Linux • Docker / EasyPanel"]
      T
      A
      D
      V
    end
    G["GitHub • versionamento"] -. "Entrega controlada" .-> H
    classDef primary fill:#0e7490,color:#fff,stroke:#155e75
    class T,A,D primary
```
O proxy controla o encaminhamento, a autenticação valida o acesso e o Harness oferece a interface e o ambiente de trabalho. Os serviços permanecem separados por responsabilidade.

## Capacidades e benefícios

| Capacidade | Benefício |
| --- | --- |
| Acesso remoto protegido | Utilização de ferramentas sem expor diretamente serviços internos. |
| Authelia e 2FA | Camada de autenticação reutilizável com segundo fator. |
| Traefik e HTTPS | Roteamento por domínio e proteção do tráfego. |
| Harness com sessão persistente | Continuidade do ambiente de trabalho no servidor. |
| APIs de modelos | Separação entre execução local/remota e inferência no provedor. |
| Git/GitHub e Remote-SSH | Versionamento, manutenção remota e documentação de decisões. |

## Tecnologias e ambientes

| Camada | Ferramentas |
| --- | --- |
| Infraestrutura | VPS Hostinger, Linux, Docker, EasyPanel |
| Rede e acesso | DNS, domínios, HTTPS, Traefik, Authelia, TOTP/WebAuthn |
| Agente | DeepSeek Harness (dsh), API DeepSeek; adaptadores de outros provedores suportados pelo Harness |
| Desenvolvimento | VS Code, Remote-SSH, Git/GitHub, arquivos de configuração versionados |
| Persistência | Volumes Docker, configurações e dados de sessão protegidos |

## Fluxo de operação

```mermaid
flowchart LR
    A["Abrir interface"] --> B["Autenticação"]
    B --> C{"Acesso permitido?"}
    C -->|Sim| D["Sessão do agente"]
    D --> E["API do modelo"]
    E --> D
    C -->|Não| F["Acesso bloqueado"]
```
A montagem e o teste de ponta a ponta do Harness foram registrados em agosto de 2026. A documentação posterior registra evolução da biblioteca de documentação privada e possibilidades multi-provedor; um gateway unificado de modelos permanece uma possibilidade, não uma entrega anunciada.

## Documentação técnica

- [Contexto do projeto](docs/PROJECT_CONTEXT.md)
- [Orquestração documental](docs/CONTEXT_ORCHESTRATION.md)
- [Validação e roadmap](docs/FEATURE_VALIDATION_AND_ROADMAP.md)
- [Orientações de implantação](docs/DEPLOY.md)

| Diretório | Responsabilidade |
| --- | --- |
| `dsh/` | Empacotamento do Harness e proxy interno |
| `authelia/` | Exemplos de configuração de autenticação |
| `traefik/` | Configuração de roteamento |
| `scripts/` | Automação e histórico de configuração |
| `docs/` | Arquitetura, contexto, decisões e operação |

## Segurança

As credenciais reais e os dados de sessão não fazem parte desta apresentação. O acesso aos serviços é restrito a usuários autorizados. Configurações de exemplo não devem ser utilizadas em produção sem revisão. A publicação temporária do repositório não libera acesso ao ambiente.

---

**Projeto de Leonardo Cunha** · Integração de ferramentas existentes, arquitetura de implantação, configuração assistida por IA, segurança e validação.

[UpexFlow](https://upexflow.com/) · [LinkedIn](https://www.linkedin.com/in/cunha-leo/)
