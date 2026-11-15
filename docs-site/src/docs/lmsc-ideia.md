> Status: ideia registrada · app antigo encerrado · registrado em 2026-11-15

# LMSC — Lexicon Memory Studio Cunha

O LMSC foi o primeiro app web do Leonardo para **registrar, organizar e estudar vocabulário em inglês**: palavras, expressões e frases guardadas junto com o contexto em que apareceram. Esta página guarda a ideia e o que foi aprendido, porque o app antigo foi encerrado e a ideia vai renascer como um novo app, com outras tecnologias.

O código da versão antiga continua no repositório privado `cunha-leo/lmsc-app` (versão 1.0.3, última atualização em 30/07/2026). Nunca foi publicado na VPS: rodava só na máquina dele, com o banco na VPS acessado por túnel SSH. O serviço do banco (`lmsc-db`) foi apagado da VPS em 15/11/2026, sem backup, a pedido do Leonardo.

## A ideia em uma frase

Não é um dicionário nem um cartão de decorar: é um **caderno vivo de vocabulário com origem**. Cada entrada lembra de onde veio (reunião, vídeo, livro), em que frase apareceu e o que significa naquele contexto.

## O que a versão antiga fazia

- Cadastro, login e logout, com perfis OWNER, ADMIN e USER.
- Cada pessoa vê só as próprias entradas.
- Entradas de quatro tipos: palavra, expressão, frase e outro.
- Cada entrada guarda termo base, frase, significado, contexto, fonte, tags e uma imagem (link ou upload).
- Agrupamento por termo: várias frases do mesmo termo ficam juntas.
- Busca e filtros.
- Painel administrativo com estatísticas e gerenciamento de usuários.
- Tela de conta com perfil e troca de senha.

## Como era construído

| Camada | Tecnologia |
|---|---|
| Site | React 18, TypeScript e Vite |
| API | Fastify e TypeScript |
| Banco | PostgreSQL, acessado pelo Prisma |
| Login | Cookie HttpOnly com token assinado (HMAC-SHA256) e senha com scrypt |
| Imagens | Arquivos em disco na própria API |

## O modelo de dados (resumo)

- **Usuário:** nome, e-mail, senha protegida, perfil, ativo ou não, e campos preparados para verificar e-mail e recuperar senha.
- **Entrada:** o item de vocabulário, com tipo, termo base, frase, significado, contexto, imagem e um campo livre extra.
- **Fonte, Tag e Grupo de termo:** de onde veio, como classificar e como juntar entradas do mesmo termo.

## O que ficou incompleto (aprendizados)

- Nunca foi publicado: faltou Dockerfile, volume para as imagens e endereço público.
- O envio de e-mail não existia: links de verificação e de recuperação de senha só apareciam no console da API.
- Não havia testes automatizados.
- As imagens ficavam em disco local e se perderiam a cada atualização em produção.
- A política de CORS precisava de revisão antes de qualquer uso público.
- Banco e app moravam em lugares diferentes (banco na VPS, app no computador), o que exigia túnel SSH.

## Pontes com outros projetos

- O UpexNote tem uma ideia anotada (não comprometida) de ligar vocabulário técnico de reuniões ao LMSC, com tradução contextual e estudo em dupla-língua.

## Para a próxima versão

Estas são sugestões, ainda não decididas. Nada aqui foi aprovado.

- Nascer já publicado, no mesmo servidor, com o login único da UpexFlow em vez de um login próprio.
- Guardar imagens em armazenamento persistente desde o início.
- Reaproveitar o que o app antigo já provou: entrada com contexto e fonte, e agrupamento por termo.
- Definir antes de programar o que "estudar" significa: revisão espaçada, quiz ou só consulta.
- Escolher as tecnologias novas só depois de decidir o que o app precisa fazer.
