# Arquitetura

O UpexNote é **local-first**: a experiência principal vive no computador do usuário. Serviços centrais na VPS cuidam só de identidade, administração, telemetria consentida e atendimento.

## Visão geral

```text
Desktop UpexNote (Tauri + React + TypeScript)
        │ comandos Rust + eventos NDJSON
        ▼
Worker local em Python (sidecar)
  ├─ lê arquivos locais e extrai áudio
  ├─ transcreve e guarda raw/clean
  ├─ Windows Credential Manager (credenciais)
  └─ SQLite local ou Postgres por túnel SSH

API central FastAPI (/v1, só HTTPS)
  ├─ recuperação de senha e MFA administrativo
  ├─ telemetria anônima com opt-in
  ├─ tokens de instalação
  └─ suporte
        ▼
Postgres no EasyPanel (VPS)
```

## As peças

| Peça | Tecnologia | Papel |
|---|---|---|
| Aplicativo | Tauri 2, React 19, TypeScript, Vite | A janela que você usa no Windows |
| Shell nativo | Rust | Comandos assíncronos para o worker, sem travar a janela, e o túnel SSH persistente |
| Worker | Python empacotado com PyInstaller | Mídia, transcrição, arquivos locais, banco e credenciais |
| API central | FastAPI | Identidade, MFA, telemetria e suporte, atrás de HTTPS |
| Banco | SQLite local e Postgres na VPS | Dados locais e dados centrais |

O worker **não é um servidor HTTP local**: o aplicativo o lança e troca mensagens por entrada e saída padrão. Operações longas emitem eventos de progresso em NDJSON. Isso evita portas abertas e problemas de CORS.

## Prateleiras (bounded contexts)

O UpexNote é um **monólito modular organizado por prateleiras**. Cada prateleira tem responsabilidade, navegação e ciclo de vida próprios.

| Prateleira | Limite | Persistência |
|---|---|---|
| Transcriptions | Entrada, raw, clean, métricas, problemas e a Biblioteca | Domínio de transcrição |
| Documents | Prévia estruturada, perfis e blocos | Schema `documents` |
| Notebooks | Árvore, notas, anotações, referências e exportação | Schema `notebooks` |
| Settings | Aparência, tipografia, paths, motores, privacidade e segurança | Local por padrão |
| Administration | Usuários, auditoria, telemetria, suporte e Data Studio | Schemas `support` e `data_studio` |

**Menu e schema não têm relação de um para um.** O menu organiza a experiência; o schema delimita responsabilidade e vida dos dados.

## Banco: matriz e satélites

Novos domínios usam schemas separados, nomeados em inglês. O suporte e os documentos seguem o padrão **matriz e satélites**: uma tabela-mãe com a identidade (por exemplo `support.tickets`) e tabelas pequenas penduradas nela, para descrição, comentários, anexos, histórico e auditoria.

## Fluxo da transcrição

```text
arquivo → worker extrai áudio → motor transcreve → grava raw e clean
        → grava no disco local primeiro → depois tenta o banco (best-effort)
```

Se a VPS cair, o resultado local continua intacto: **a falha de um serviço central nunca pode apagar nem bloquear o arquivo local**.
