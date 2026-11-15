# UpexNote

> Transcreva, organize e explore suas conversas.

O UpexNote é um aplicativo Windows que transforma **áudios e vídeos** (reuniões, aulas, vídeos) em transcrição, em conteúdo organizado e em material de estudo. Ele é um dos produtos do ecossistema UpexFlow e vive **no seu computador**: o material bruto só sai da máquina quando você escolhe.

## Por que ele existe

Nasceu de uma dor real: reuniões e estudos, muitas vezes com mais de um idioma (português de Portugal, português do Brasil e inglês técnico), exigiam rever gravações, pausar e anotar. O UpexNote substitui esse trabalho manual e o fluxo antigo de scripts de terminal.

## A ideia central: três camadas

```text
Transcrição (a fonte, imutável)
   → Prévia estruturada (para entender rápido, só leitura)
      → Caderno (para editar, estudar e guardar conhecimento)
```

Cada camada tem identidade própria. Um resumo, uma limpeza ou uma edição **nunca substitui em silêncio** o que veio antes.

## O que ele já faz (versão 0.44.0)

- **Transcrição** de arquivos de áudio e vídeo com vários motores, guardando sempre o original (RAW) e uma versão para leitura (clean).
- **Biblioteca** por usuário, com busca, edição do texto clean, avisos, histórico e auditoria.
- **Prévia estruturada:** o transcript vira conteúdo organizado, com objetivo, blocos, decisões, riscos e glossário.
- **Caderno:** árvore de projetos, pastas, cadernos, seções e notas, com anotações, referências, links entre notas, glossário e exportação.
- **Administração:** usuários, atividade, auditoria, telemetria, suporte e Data Studio.
- **Conta e segurança:** e-mail e senha, Google, GitHub, recuperação de senha e verificação em duas etapas para administradores.
- **Experiência:** temas, tipografia, densidade, zoom e interface em português, inglês e espanhol.

## Onde está

| Item | Onde |
|---|---|
| Aplicativo | Windows, instalado no computador do usuário |
| Código | Repositório `cunha-leo/upexnote` no GitHub |
| API central | Serviço FastAPI na VPS, em `api.upexflow.com` |
| Banco central | Postgres na VPS (EasyPanel) |

## Quem conduz

Leonardo Cunha concebe, arquiteta e valida o produto. A IA entra como alavanca de pesquisa, código e documentação, sempre sob o contexto, a correção e o aceite dele.

## Nesta seção

- **Produto e princípios:** o que é, para quem e as regras que não mudam.
- **Arquitetura:** como o aplicativo, o worker e a API se encaixam.
- **Transcrição e motores:** o que foi testado e qual motor faz o quê.
- **Caderno:** a camada de edição e estudo.
- **Administração e Data Studio:** governança, suporte e consulta ao banco.
- **Dados e privacidade:** onde cada dado fica e como é protegido.
- **Na VPS:** o que roda no servidor e como é a operação.
- **Roadmap:** o que está entregue, o que vem depois e o que é só ideia.
- **Linha do tempo:** a evolução por versões.
- **Documentos e continuidade:** como uma IA ou pessoa retoma o trabalho sem se perder.
