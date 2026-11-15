# Caderno

O Caderno é a terceira camada: o lugar de **editar, estudar e guardar conhecimento pessoal**. Foi pensado como um ambiente livre, hierárquico e expansível, na intenção de ferramentas como Notion, OneNote e Word, mas ligado de volta à origem.

## Hierarquia

```text
Projeto ou pasta
└─ Caderno
   ├─ Seção (opcional)
   │  └─ Nota
   └─ Nota
```

Uma transcrição ou prévia só aparece no Caderno depois de **Salvar no Caderno**. Ela não entra sozinha só por existir na Biblioteca.

## O que o Caderno faz

| Recurso | Como funciona |
|---|---|
| Notas editáveis | Documento contínuo, sem caixas em cada bloco; estrutura e IDs ficam invisíveis por baixo |
| Anotações | Selecione palavra, trecho ou seção e comente, destaque ou referencie |
| Referências | Fontes e links de estudo ligados ao trecho |
| Links entre notas | Ligação nota para nota, com backlinks |
| Glossário e dicionário | Consulta manual de definições, com inclusão explícita no glossário pessoal |
| Balão ao selecionar | Atalho direto para dicionário e comentário na palavra |
| Exportação | Arquivo `.zip` com `.md`, `.docx` e um prompt pronto para outra IA, no idioma da reunião |

## Salvar no Caderno

Cria uma **cópia editável** com a linhagem registrada (de qual transcrição e prévia veio). Não torna a prévia editável e não altera a transcrição. Também não cria vínculo vivo: regenerar a prévia não sobrescreve o seu trabalho.

## Prévia e Caderno são coisas diferentes

| | Prévia estruturada | Caderno |
|---|---|---|
| Para que serve | Entender rápido | Trabalhar e estudar |
| Edição | Só leitura | Editável |
| Onde vive | Schema `documents` | Schema `notebooks` |
| Ciclo de vida | Versionada, rastreável | Independente, com linhagem |

## Exportação e pacote para IA

Você escolhe as camadas: corpo da nota, comentários, referências, glossário, palavras-chave, proveniência e o prompt. O prompt explica a origem, a estrutura, o objetivo de estudo, os limites factuais e como outra IA deve continuar. **Notas pessoais nunca entram em silêncio.**

## Segurança

Toda coleção, nota, anotação e referência tem dono. O conteúdo fica local por padrão e não entra em telemetria. Enviar a uma IA exige ação, fornecedor e custo visíveis. Excluir uma coleção não apaga em silêncio as fontes em `transcriptions` ou `documents`.

## O que ainda falta

- Cache unificada do Caderno e colapsar e expandir a árvore.
- **Chat ancorado** no material, só depois de conteúdo, âncoras, histórico e custo estarem estáveis.
- Material de estudo: explicações, fluxos, tabelas e quiz.
