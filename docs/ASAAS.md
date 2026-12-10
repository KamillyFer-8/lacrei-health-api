# Demonstração do split Asaas

A API recebe a solicitação de cobrança vinculada a uma consulta existente. O serializer valida os dados, o serviço monta o formato de uma cobrança avulsa e o gateway local devolve uma cobrança fictícia pendente. A simulação não tem persistência, rede externa, liquidação ou taxas.

## Executar

Cadastre uma consulta vinculada a um profissional da sua conta e use o ID na URL `POST /api/v1/appointments/{id}/payments/`. Envie o JWT no cabeçalho `Authorization: Bearer <access>` e o corpo abaixo.

```json
{"value":"100.00","dueDate":"2026-12-08","split":[{"walletId":"wallet_demo","fixedValue":"30.00"}]}
```

Exemplo de resposta HTTP 201:

```json
{"id":"mock_exemplo","status":"PENDING","externalReference":"appointment:1","value":"100.00","netValue":"100.00","split":[{"walletId":"wallet_demo","fixedValue":"30.00"}],"simulated":true}
```

O serviço inclui `customer` e `billingType` demonstrativos e usa `Decimal` até a renderização da resposta. O mock limita a demonstração a repasses fixos e trata o valor bruto como líquido. No Asaas, o split considera o líquido após taxas e depende de carteiras habilitadas. O Sandbox requer conta, credencial, cliente e carteira de teste. A validação atual roda integralmente com o gateway local e custa R$ 0,00.

## Limitações do mock

Cada chamada gera um novo ID fictício em memória e retorna `PENDING`. O mock não se comunica com o Asaas, não persiste cobranças, não processa webhooks e não movimenta dinheiro. Suporta apenas repasses fixos e usa `netValue` igual a `value`. A simulação não desconta taxas nem acompanha liquidação, recusas, estornos ou estados posteriores.

A API retorna 400 para entrada inválida, 404 para consulta ausente ou fora da conta e 503 com mensagem genérica quando o gateway fica indisponível.

Os quatro testes do mock passaram com PostgreSQL. O teste de sucesso verificou o split retornado e o payload entregue ao gateway. A demonstração autenticada via HTTPS em staging local retornou HTTP 201, estado `PENDING` e repasse fixo fictício de R$ 30,00 sobre a cobrança de R$ 100,00.

[Criação de cobranças](https://docs.asaas.com/reference/criar-nova-cobranca) · [Guia de split](https://docs.asaas.com/docs/split-de-pagamentos)

## Proposta de integração real

Reaproveitar a rota da consulta, o controle de propriedade, a validação com `Decimal` e a separação entre serializer, serviço e gateway. Em uma evolução futura, o serviço registraria a intenção antes da chamada externa e o gateway implementaria o contrato HTTP. O cliente e as carteiras seriam resolvidos a partir de registros autorizados pelo servidor. Uma consulta não contém dados de identificação do pagador. O cadastro e os dados mínimos necessários dependeriam de decisão de produto e privacidade.

1. **Configuração.** Usar contas e chaves distintas para Sandbox e produção. Configurar as bases oficiais `https://api-sandbox.asaas.com/v3` e `https://api.asaas.com/v3`, transmitir a chave no cabeçalho `access_token` e identificar a aplicação pelo `User-Agent`. Armazenar e rotacionar as chaves como segredos, fora de respostas e logs. Homologar com dados fictícios no Sandbox antes de qualquer uso real. [Sandbox](https://docs.asaas.com/docs/sandbox) · [Autenticação](https://docs.asaas.com/docs/autentica%C3%A7%C3%A3o-1)
2. **Cobrança e split.** Identificar ou cadastrar o cliente no Asaas e guardar o ID `customer` ligado ao pagador local. Criar a cobrança com `POST /v3/payments`, usando `customer`, `billingType`, `value`, `dueDate` e uma `externalReference` gerada para a operação. Em contas habilitadas para split, usar `split[].walletId` com `fixedValue` ou `percentualValue` conforme o contrato e os beneficiários autorizados. O percentual é calculado sobre o líquido após taxas. Registrar o líquido informado pelo provedor quando disponível. Regras financeiras e a seleção de meios de pagamento dependem de aprovação institucional. [Cobranças](https://docs.asaas.com/docs/guia-de-cobrancas) · [Split em cobranças avulsas](https://docs.asaas.com/docs/split-em-cobrancas-avulsas)
3. **Idempotência e falhas.** Reservar uma chave estável e única por intenção local antes do primeiro POST, com restrição no banco para evitar envios concorrentes. Uma repetição do pedido com a mesma chave e os mesmos dados recupera a operação existente. Tratar timeout e resposta ambígua como resultado local indeterminado, reconciliar por ID externo ou pela mesma `externalReference` e cliente. A referência é de correlação e não garante de-duplicação pelo Asaas. Evitar reenviar POST automaticamente enquanto não houver confirmação confiável de que nenhuma cobrança foi criada. Encaminhar divergências à revisão. [Retries e idempotência](https://docs.asaas.com/docs/retries-e-idempot%C3%AAncia) · [Listar cobranças](https://docs.asaas.com/reference/listar-cobrancas)
4. **Webhooks e reconciliação.** Validar o cabeçalho `asaas-access-token` em tempo constante contra um segredo exclusivo de webhook. Persistir o `id` do evento com restrição de unicidade e responder HTTP 200 após persistência, inclusive para reenvio já registrado. Processar assincronamente e aplicar mudanças de status em transação. Quando houver eventos fora de ordem ou diferenças de valor, consultar o estado atual no Asaas pelo ID externo e reconciliar os registros. Preservar apenas o necessário para auditoria, com acesso restrito e sem segredos ou dados financeiros nos logs. [Recebimento de webhooks](https://docs.asaas.com/docs/receba-eventos-do-asaas-no-seu-endpoint-de-webhook) · [Eventos de cobrança](https://docs.asaas.com/docs/webhook-para-cobrancas)

```mermaid
sequenceDiagram
    actor User as Usuário
    participant API as API Django
    participant DB as PostgreSQL
    participant Asaas
    User->>API: Solicita cobrança de consulta própria
    API->>DB: Confere propriedade e reserva intenção única
    API->>Asaas: Cria cobrança com cliente, split e externalReference
    alt Resposta confirmada
        Asaas-->>API: ID e estado da cobrança
        API->>DB: Registra cobrança externa
        API-->>User: Resultado da solicitação
    else Resultado ambíguo
        API->>DB: Registra pendência de reconciliação
        API-->>User: Solicitação em reconciliação
    end
    Asaas->>API: Notificação autenticada
    API->>DB: Persiste evento único
    API-->>Asaas: HTTP 200
    API->>DB: Aplica evento e atualiza cobrança
```

| Entidade proposta | Dados e integridade |
| --- | --- |
| Cobrança | Consulta, pagador local, ID do cliente no provedor, chave única da intenção, referência de correlação, ID externo único quando disponível, moeda, valores bruto e líquido, vencimento, status do provedor e situação operacional local |
| Beneficiário da cobrança | Vínculo com a cobrança, carteira autorizada, modalidade do split, valor fixo ou percentual e valores efetivos recebidos quando reportados |
| Evento | ID de evento único por ambiente, ID da cobrança externa, tipo, momento de recepção e processamento e dados mínimos para auditoria |

A homologação futura combina testes de contrato do gateway e fluxos de Sandbox com cliente e carteiras fictícios. Cobrir criação e rejeição, timeout com reconciliação, tentativas simultâneas, eventos repetidos e fora de ordem, token de webhook inválido e acesso entre usuários. A implementação atual continua restrita ao mock.
