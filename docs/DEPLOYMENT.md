# Deploy e rollback

## Arquitetura

Um Caddy recebe HTTPS e encaminha cada hostname ao Gunicorn do ambiente correspondente. Cada ambiente tem projeto Compose, rede privada, PostgreSQL, volume, arquivo de configuração e credenciais próprios. A rede entre Caddy e API é dedicada ao ambiente. O PostgreSQL não publica portas. O Docker limita os logs de cada serviço a três arquivos de 5 MiB.

O destino AWS previsto é uma EC2 Linux x86_64 única. Os ambientes compartilham CPU, RAM e disco da instância. A topologia é demonstrativa e não oferece alta disponibilidade.

## Demonstração local

Use Bash, Docker Compose e a partir da raiz do repositório execute:

```bash
mkdir -p deploy/state
cp deploy/.env.example deploy/state/staging.env
cp deploy/.env.example deploy/state/production.env
```

Edite os arquivos para gerar chaves Django aleatórias com pelo menos 50 caracteres e senhas PostgreSQL diferentes. Use `DJANGO_ENV=staging` e `DJANGO_ALLOWED_HOSTS=staging.localhost` no primeiro arquivo, e `DJANGO_ENV=production` e `DJANGO_ALLOWED_HOSTS=production.localhost` no segundo.

```bash
sha=$(git rev-parse HEAD)
docker build -t "lacrei-health-api:$sha" .
bash deploy/release.sh stage staging "$sha"
bash deploy/release.sh promote production "$sha"
export STAGING_SITE=staging.localhost PRODUCTION_SITE=production.localhost
export ACME_MODE=internal_tls
docker compose -p lacrei-edge -f deploy/edge.yaml up -d
```

A interface HTTPS local fica em `https://staging.localhost:8443` e `https://production.localhost:8443`. Extraia e confie apenas para a demonstração na CA local do Caddy. Em Bash:

```bash
docker compose -p lacrei-edge -f deploy/edge.yaml cp caddy:/data/caddy/pki/authorities/local/root.crt deploy/state/local-ca.crt
curl --fail --cacert deploy/state/local-ca.crt --resolve staging.localhost:8443:127.0.0.1 https://staging.localhost:8443/health/
curl --fail --cacert deploy/state/local-ca.crt --resolve production.localhost:8443:127.0.0.1 https://production.localhost:8443/health/
```

No curl do Windows com Schannel, use `--ssl-revoke-best-effort` se a CA interna não fornecer dados de revogação. Mantenha `--cacert` para validar a cadeia e o hostname.

O smoke test de cada release consulta saúde com PostgreSQL, schema, Swagger e autenticação obrigatória. No host, use a CA local para verificar o caminho externo por HTTPS.

## GitHub Actions

Em pull requests e pushes para `main` ou `feature/*`, `ci.yml` usa runner hospedado para verificar lock, Ruff, formatação, migrações, APITestCase no PostgreSQL, cobertura e OpenAPI antes de construir a imagem. Em push aprovado para `main`, com `LACREI_DEPLOY_ENABLED=true`, a imagem marcada pelo SHA segue como artefato por um dia. Configure o GitHub Free sem excedentes pagos e confira a cota de armazenamento e minutos antes de ativar a transferência.

O workflow de deploy aceita apenas um CI bem-sucedido disparado por push para `main` do próprio repositório. O runner baixa o artefato da execução correspondente, importa a imagem e executa migrações, health check e smoke test em staging. A promoção manual parte de `main`, recebe o SHA completo e compara o ID local da imagem com a versão atual validada em staging. Ambos os ambientes usam o mesmo ID. A concorrência do Actions e o lock do host evitam alterações simultâneas.

O runner Linux de deploy fica na instância e conecta ao GitHub por saída HTTPS. Registre-o no repositório privado, com rótulo `lacrei-deploy`, para uso exclusivo por mantenedores confiáveis. O acesso ao Docker equivale a privilégios administrativos no host. Defina `LACREI_STATE_DIR=/srv/lacrei/state` no ambiente do serviço do runner e garanta que essa pasta tenha permissões restritas e exista fora do checkout. Mantenha acesso de gravação a `main` restrito. O CI de pull requests usa somente runner hospedado.

## AWS e custo

Antes do provisionamento, o CloudShell confirmou Free Account Plan ativo, US$ 100,00 de créditos disponíveis e expiração em 18/02/2027. O console indicou elegibilidade para a AMI Amazon Linux 2023 x86_64 e a `t3.small` em São Paulo. A instância usa 8 GiB de gp3 criptografado, um IPv4 público, IMDSv2 e créditos de CPU em modo Standard. A estimativa de tabela é de aproximadamente US$ 14 em créditos em 14 dias, sem incluir tráfego. A conta permaneceu no plano gratuito. O GitHub Actions tem orçamento de US$ 0,00 com bloqueio de excedentes.

A EC2 `i-0afd8783365ae46d4` em `sa-east-1` usa os nomes `staging.18-231-166-223.sslip.io` e `production.18-231-166-223.sslip.io`. O grupo de segurança aceita HTTPS e HTTP para redirecionamento e ACME. A porta SSH recebe conexões somente do IP da estação administrativa. O PostgreSQL, o Gunicorn e o Docker permanecem nas redes internas. O runner `lacrei-ec2-sao-paulo` pertence apenas ao repositório privado.

Inicie o proxy com os nomes DNS públicos, `ACME_MODE=public_tls`, `EDGE_BIND=0.0.0.0`, `EDGE_HTTP_PORT=80` e `EDGE_HTTPS_PORT=443`. O Caddy obtém certificados públicos quando os domínios e portas estão acessíveis. Use somente dados fictícios. A implantação local usa a CA interna do Caddy.

A janela da demonstração AWS é de 14 dias a partir da confirmação de que staging e produção estão publicados e passam nas verificações externas. Registre a data de publicação validada e a data de encerramento então. O prazo é operacional e não configura encerramento automático.

Publicação validada em **07/12/2026**. Encerramento previsto em **21/12/2026**, no horário de Fortaleza.

Ao encerrar a demonstração AWS, desative o workflow e remova o runner. Com autorização para remover os recursos, encerre a EC2, verifique e remova volumes, snapshots e IPs reservados dedicados à demonstração e remova os registros DNS. Confira os recursos remanescentes e o painel de cobrança da conta.

[Planos AWS](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) · [Elegibilidade EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html) · [Segurança de runners](https://docs.github.com/en/actions/reference/security/secure-use)

## Rollback

O arquivo `staging.release` ou `production.release` registra o ID atual na primeira linha e o anterior na segunda. Guarde as duas imagens no host e preserve a configuração externa compatível. Em staging, depois de validar duas imagens:

```bash
bash deploy/release.sh rollback staging
```

Em uma falha de ativação, o script tenta restaurar o ID ainda registrado como atual e executa novamente as verificações. No GitHub, use a operação manual de rollback do ambiente desejado. O script não reverte migrações. Use migrações compatíveis entre as duas versões e faça backup seguro antes de qualquer mudança que possa inviabilizar a restauração. Uma restauração de backup exige procedimento separado e avaliação de perda de dados.

Se uma interrupção abrupta deixar o diretório `release.lock`, confirme que nenhum deploy está em execução e inspecione o ID do container ativo antes de remover o lock e reconciliar a implantação.

## Evidência da demonstração local

No primeiro release, staging e produção usaram a imagem `sha256:43a661e99dc48f47fc5c6cbbccd030b8667f580115420702e6beb2b446a071b6`. Uma segunda imagem de teste, com rótulo de revisão diferente, foi ativada apenas em staging. O rollback restaurou exatamente o ID original, manteve produção na mesma imagem e passou nos smoke tests. A tabela de verificação externa confirmou HTTP 200 em `/health/`, `/api/docs/` e no bundle do Swagger nos dois hosts HTTPS locais.

## Evidência da demonstração AWS

- O CI remoto aprovou Ruff, formatação, migrações, testes no PostgreSQL, cobertura, OpenAPI e build. [Execução do CI](https://github.com/KamillyFer-8/lacrei-health-api/actions/runs/47871817937)
- A imagem do commit `8af42de` passou em staging e foi promovida a produção sem reconstrução. Em ambos os ambientes, o ID inspecionado foi `sha256:b9601afaf2c37016dd31bab344d4724e22ac2b2cd54d0088b2110950c1a0ae36`. [Staging](https://github.com/KamillyFer-8/lacrei-health-api/actions/runs/47872148473) · [Produção](https://github.com/KamillyFer-8/lacrei-health-api/actions/runs/47872392840)
- O rollback em staging restaurou `sha256:91e664cd8be61b72f6fef56bff41b9e7552b04c41535b56afdb8e5e877b53893` e deixou produção no ID promovido. Após a demonstração, a versão atual voltou a staging. [Rollback](https://github.com/KamillyFer-8/lacrei-health-api/actions/runs/47872621464)
- A verificação HTTPS externa confirmou saúde e Swagger em staging e produção. O teste funcional em staging emitiu e renovou JWT, criou profissional e consulta fictícios, verificou o filtro e validou o split pendente. Os dados do teste foram removidos.
