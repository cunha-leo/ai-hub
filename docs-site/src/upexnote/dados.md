# Dados, privacidade e segurança

## Onde cada dado fica

| Dado | Regra |
|---|---|
| Vídeo bruto | Fica no local de origem. Nunca é copiado sozinho para GitHub, VPS ou Drive |
| Áudio temporário | Cache local que pode ser apagado. Só vai a um motor na nuvem por escolha sua |
| Transcript raw | Referência imutável |
| Clean e derivados | Identificados como derivados, guardados primeiro no seu computador |
| Histórico remoto | Gravação best-effort no Postgres. Se a VPS falhar, o arquivo local fica |
| Credenciais | Windows Credential Manager no aplicativo e variáveis protegidas na VPS. Nunca Git, logs ou chat |
| Evidências de suporte | Metadados e hash no banco. Arquivo no Drive autorizado |

## Quem vê o quê

- A transcrição e o Caderno de cada pessoa são dela. A administração **não recebe acesso ao conteúdo pessoal** só por existir.
- A telemetria é opcional e anônima, sem conteúdo.
- Um diagnóstico individual futuro exigiria consentimento próprio, identificador pseudônimo e ligação a um chamado de suporte.

## Contas e acesso

- Login por e-mail e senha, Google (OAuth) e GitHub (Device Flow).
- Recuperação de senha com códigos e tokens de uso único, guardados só como hash.
- A área administrativa exige elevação com verificação em duas etapas (aplicativo autenticador ou código por e-mail). As sessões são opacas e revogáveis, e o segredo do autenticador é cifrado no servidor.

## Regras de segurança do trabalho

- Nunca expor ou registrar segredos, tokens, senhas, áudio, vídeo ou transcrições privadas.
- Chamadas a motores pagos só por ação explícita, com fornecedor e custo visíveis.
- Nada de deploy, mudança externa, push ou operação destrutiva sem autorização específica.
- Material pessoal e editorial fica fora do repositório do produto.
- No repositório público, valores reais de infraestrutura (host, porta, usuário, chaves, caminhos) são substituídos por marcadores. A tabela de equivalência fica num arquivo local, fora do Git.

## Possibilidades futuras (não aprovadas)

Modo de equipe e organização, telemetria organizacional, infraestrutura corporativa gerenciada. Estão registradas como ideias, sem compromisso.
