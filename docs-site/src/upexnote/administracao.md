# Administração, Suporte e Data Studio

A **Administração** é a prateleira de governança do aplicativo. Só contas autorizadas chegam nela, e ações sensíveis pedem uma segunda verificação.

## Menu da Administração

```text
Administration
├─ Users
├─ Activity
├─ Audit
├─ Telemetry
├─ Support
└─ Data Studio
```

Os submódulos ficam no menu lateral, recolhidos ou expandidos. Não se usam fileiras de abas horizontais como navegação principal.

## Users, Activity, Audit e Telemetry

- **Users:** contas e papéis, com hierarquia de permissões.
- **Activity:** o que aconteceu no aplicativo, com filtros por opções reais.
- **Audit:** registro de eventos mostrado de forma legível. Não revela tokens, chaves, hashes nem escopos de login.
- **Telemetry:** opcional, anônima e sem conteúdo. Aceita só identificador anônimo, versão, motor, duração, custo estimado, região e código de erro. Transcrição, mídia, caminhos e credenciais são recusados.

## Suporte

O suporte é um departamento próprio, no schema `support`, com o fluxo **painel operacional → caixa de entrada → caso detalhado**.

| Parte | Função |
|---|---|
| `tickets` | O caso: número imutável, solicitante, estado, prioridade |
| Descrição e comentários | O que foi pedido e a conversa |
| Anexos | Só metadados e verificação (hash), nunca o arquivo dentro do banco |
| Histórico de estados | Cada mudança, quem fez e por quê |
| Atribuições | Quem cuida do caso, agora e antes |
| Notificações e auditoria | Fila de e-mails e trilha de tudo |

Estados: aberto, em andamento, aguardando cliente, resolvido e fechado. Nenhum caso, comentário ou anexo é apagado em rotinas normais. As respostas administrativas usam a identidade oficial `@upexnote`, e o e-mail de suporte é um alias da UpexFlow.

As evidências (imagem ou PDF) passam por uma área temporária na VPS e seguem para o arquivo no Google Drive, com conferência de checksum e dois arquivos por caso: `case.json` (para máquinas) e `case.md` (para pessoas). **Esse volume persistente e o job final ainda estão no backlog.**

## Data Studio

Uma ferramenta dentro do aplicativo para explorar, consultar e relacionar dados Postgres sem depender de programa externo. Foi pensado com nomes genéricos para poder virar, no futuro, um produto UpexFlow à parte.

| Versão | O que entrou |
|---|---|
| 0.25 | Catálogo por schema, leitura paginada, filtros e **construtor visual** (SELECT, joins, INSERT, UPDATE, DELETE, criar e alterar tabela) |
| 0.26 | **SQL Editor** com autocomplete do catálogo, oito temas e execução protegida |
| 0.27 | **Saved Queries**: consultas nomeadas com parâmetros `:nome`, histórico e arquivamento |
| 0.28 | **Diagramas ER** por schema, por tabela ou por consulta, com exportação em PNG |

### Corredor de segurança

```text
tela administrativa → sessão com MFA → comando em lista fechada
  → payload por stdin → validação na API → role=admin revalidado no banco
  → operação protegida e auditada
```

- Valores sempre como parâmetros, identificadores montados pelo driver.
- Colunas ligadas a senha, token, segredo, hash e credencial são mascaradas.
- Alterações exigem plano confirmado por hash, transação e auditoria. UPDATE e DELETE sem condição são bloqueados.
- Resultados e valores de parâmetros não são guardados.

### Ainda não existe

Agendador, jobs, eventos, entregas, API, webhooks e conectores externos. Cada fase exige autorização e critério de aceite próprios.
