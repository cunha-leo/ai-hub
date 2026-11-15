# Produto e princípios

## Propósito

O UpexNote atende sobretudo reuniões com português de Portugal, português do Brasil e inglês técnico. Ele preserva a transcrição real como fonte e a torna útil para leitura, pesquisa, estudo e reutilização.

Hoje o foco é **transcrever arquivos** (vídeo ou áudio que já existem). Captura ao vivo por microfone, voz sintetizada e tradução contextual ficam para fases posteriores.

## Para quem é

Primeiro, para o próprio criador: uma ferramenta pessoal excelente. A possibilidade de virar produto comercial fica aberta, mas **não é presumida**: só avança se o uso por outras pessoas mostrar procura real.

## O que já está entregue

| Área | O que existe |
|---|---|
| Transcrição | Vários motores, escolha explícita, progresso, custo, duração, idioma e diarização (quem falou) |
| Biblioteca | Busca, detalhe, edição do clean, problemas, histórico e auditoria |
| Prévia estruturada | Leitor em só leitura, com blocos semânticos, glossário e retorno à origem |
| Caderno | Árvore, notas editáveis, anotações, referências, links, glossário e exportação |
| Conta | E-mail e senha, Google, GitHub, recuperação de senha, sessão persistente |
| Administração | Users, Activity, Audit, Telemetry, Support e Data Studio |
| Experiência | Temas, tipografia, densidade, zoom e três idiomas de interface |

## Princípios que não mudam

1. **O transcript bruto é imutável.** Limpeza, resumo e estudo são cópias derivadas e identificadas.
2. **O vídeo bruto não sai da máquina sozinho.** O áudio só vai a um motor na nuvem quando você escolhe um.
3. **Privacidade e custo ficam claros antes de processar.** Motor, fornecedor e custo aparecem antes de qualquer chamada paga.
4. **Credenciais nunca aparecem** em arquivos versionados, argumentos, logs, capturas de tela ou chat.
5. **Acessibilidade é requisito:** temas claro e escuro, contraste, foco e estados explícitos.
6. **A administração navega pelo menu lateral**, não por abas horizontais.
7. **Cada domínio novo ganha seu próprio schema** no Postgres, com nome em inglês.

## Como uma tela é considerada pronta

Ela precisa responder, em poucos segundos: onde estou, o que preciso fazer agora, o que aconteceu com minha ação e como volto ou aprofundo sem me perder. Uma tela só vale como entrega quando a função funciona de ponta a ponta. Protótipo visual não é entrega.

## O caminho do usuário

```text
visão geral → filtros → lista ou fila → detalhe → ação ou contexto
```

Depois de transcrever, o próprio painel oferece **Criar prévia**. Com prévia, aparecem **Ver prévia** e **Salvar no Caderno**. Com nota já criada, **Abrir no Caderno**. Na primeira vez, uma mensagem explica as camadas e deixa você adiar e retomar depois pela Biblioteca.
