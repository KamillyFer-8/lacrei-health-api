# Registro de desenvolvimento

- O Ubuntu já estava registrado como WSL 2, e o serviço PostgreSQL já estava instalado e ativo. O teste funcional do Ubuntu confirmou o suporte à virtualização mesmo com propriedades CIM negativas.
- A inspeção de WSL e CIM exigiu execução fora do sandbox. O WinGet não ofereceu um pacote aplicável com escopo de usuário. A instalação por usuário foi feita pelo instalador oficial assinado, com backend WSL 2.
- O primeiro teste com caminho absoluto encontrou o Docker CLI, mas o auxiliar de credenciais exigia a pasta de binários no PATH. Com o PATH atualizado para a sessão, o teste funcionou.
- O Compose usa PostgreSQL 17 como versão de referência reproduzível e isolada. O servidor nativo foi preservado.
- A imagem usa Gunicorn como usuário sem privilégios e a migração é um passo separado. O Django usa UTC e centraliza as configurações por ambiente.
- O serviço PostgreSQL nativo exigiu senha. O setup sem Docker foi validado com um cluster nativo isolado em localhost, autenticação SCRAM e credenciais efêmeras.
- A primeira suíte retornou HTTP 200 para filtro vazio porque o serializer interpretou `QueryDict` como entrada de formulário. A conversão para dicionário preserva o valor vazio como entrada inválida. Depois da correção, os 11 testes de CRUD passaram.
- O check de produção sinalizou `security.W005` e `security.W021`. HSTS está ativo para cada host. A política de subdomínios e a inclusão na lista de preload dependem de controle e compromisso de HTTPS para toda a hierarquia do domínio.
- O OpenAPI avisou que `DictField` isolado não era uma resposta reconhecida. A documentação passou a usar um objeto OpenAPI de propriedades livres para erros de validação. O teste de Swagger também expôs a ausência do backend de templates, habilitado para renderizar o HTML da documentação.
- O curl com Schannel reportou status de revogação desconhecido para o certificado interno do Caddy. A verificação local foi repetida com a CA exportada e revogação em modo melhor esforço. A validação da cadeia e do hostname permaneceu ativa.
- O actionlint inicialmente apontou o rótulo personalizado do runner. A configuração do linter passou a declarar o rótulo `lacrei-deploy`, e os dois workflows passaram na análise estática.
- Na AWS, um teste funcional em staging coincidiu com a recriação do container e recebeu HTTP 502. Após o status saudável da nova versão, JWT, filtro e split passaram via HTTPS. As trocas de versão na topologia demonstrativa podem produzir uma breve indisponibilidade.
- O GitHub Actions executou com sucesso e emitiu aviso sobre ações que declaram Node.js 20 e foram executadas com Node.js 24. Atualizar as ações oficiais para versões que declarem Node.js 24 é uma melhoria de manutenção.

## Revisão de autorização

A política de propriedade desta revisão é demonstrativa. O JWT original autenticava a conta, mas as consultas de negócio acessavam querysets globais. Agora, a API define o proprietário no servidor, restringe as consultas por conta e valida a propriedade do profissional antes de vincular um agendamento. Staff e superusuários seguem o mesmo escopo. Os testes de comportamento preservam `force_authenticate` onde ele já era usado. A suíte de integração obtém os tokens pelo endpoint real.

A migration aditiva usa uma FK nullable com `PROTECT`. Usuários com profissionais vinculados não podem ser excluídos sem tratar os relacionamentos. O operador só deve atribuir um profissional legado após verificar a relação com a conta autorizada. Faça a atribuição em manutenção, registre o responsável e confira quais consultas herdarão o acesso. O teste de migração preserva ID, dados do profissional e vínculo do agendamento.

O GIF preserva a demonstração com uma conta autenticada. Os quadros de abertura e encerramento registram os 35 testes aprovados e os 98% de cobertura verificados localmente com PostgreSQL.

O Docker Desktop não estava disponível nesta revisão. O build usou Docker Engine e Compose temporários no WSL. O primeiro daemon falhou pela ausência de `iptables`. A validação prosseguiu com os binários e extensões extraídos em uma pasta temporária.

## Limitações e melhorias

- A limitação de requisições usa cache local por processo. Para escalar o número de workers ou instâncias, avalie um cache compartilhado ou a aplicação dos limites no proxy.
- O mock Asaas é síncrono e não persiste cobranças. Uma integração posterior pode registrar identificadores externos e deduplicar webhooks conforme a proposta em ASAAS.md.
- O deploy demonstrativo usa uma instância e depende de migrações compatíveis com a imagem anterior. Em um ambiente público de longo prazo, automatize backups e pratique a restauração do banco em ambiente isolado.
