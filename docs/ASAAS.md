# Demonstração do split Asaas

A API recebe a solicitação de cobrança vinculada a uma consulta existente. O serializer valida os dados, o serviço monta o formato de uma cobrança avulsa e o gateway local devolve uma cobrança fictícia pendente. A simulação não tem persistência, rede externa, liquidação ou taxas.

## Executar

Cadastre uma consulta e use o ID na URL `POST /api/v1/appointments/{id}/payments/`. Envie o JWT no cabeçalho `Authorization: Bearer <access>` e o corpo abaixo.

```json
{"value":"100.00","dueDate":"2026-12-08","split":[{"walletId":"wallet_demo","fixedValue":"30.00"}]}
```

Exemplo de resposta HTTP 201:

```json
{"id":"mock_exemplo","status":"PENDING","externalReference":"appointment:1","value":"100.00","netValue":"100.00","split":[{"walletId":"wallet_demo","fixedValue":"30.00"}],"simulated":true}
```

O serviço inclui `customer` e `billingType` demonstrativos e usa `Decimal` até a renderização da resposta. O mock limita a demonstração a repasses fixos e trata o valor bruto como líquido. No Asaas, o split considera o líquido após taxas e depende de carteiras habilitadas. O Sandbox requer conta, credencial, cliente e carteira de teste. A validação atual roda integralmente com o gateway local e custa R$ 0,00.

## Evolução para webhooks

Em uma integração autenticada, associe o ID da cobrança no provedor à consulta e valide o token configurado no cabeçalho `asaas-access-token`. Persista o identificador único do evento com restrição de unicidade e aplique a transição de estado em transação. Eventos repetidos recebem sucesso após a deduplicação. Para eventos fora de ordem, consulte o estado do provedor antes de atualizar a cobrança. Restrinja segredos ao ambiente e mantenha dados de pagamento fora dos logs.

A API retorna 400 para entrada inválida, 404 para consulta ausente e 503 com mensagem genérica quando o gateway fica indisponível.

Os quatro testes do mock passaram com PostgreSQL. O teste de sucesso verificou o split retornado e o payload entregue ao gateway. A demonstração autenticada via HTTPS em staging local retornou HTTP 201, estado `PENDING` e repasse fixo fictício de R$ 30,00 sobre a cobrança de R$ 100,00.

[Criação de cobranças](https://docs.asaas.com/reference/criar-nova-cobranca) · [Guia de split](https://docs.asaas.com/docs/split-de-pagamentos)
