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

O repositório está público. O runner dedicado à EC2 foi desvinculado e o deploy automático está desativado. Os ambientes já publicados continuam em execução, e o CI usa runners hospedados pelo GitHub.

Em pull requests e pushes para `main` ou `feature/*`, `ci.yml` usa runner hospedado para verificar lock, Ruff, formatação, migrações, APITestCase no PostgreSQL, cobertura e OpenAPI antes de construir a imagem. Para publicação manual, `LACREI_RELEASE_ARTIFACT_ENABLED=true` disponibiliza a imagem do push em `main` como artefato por um dia. Mantenha `LACREI_DEPLOY_ENABLED=false` no repositório público. Configure o GitHub Free sem excedentes pagos e confira a cota de armazenamento e minutos antes de ativar a transferência.

O workflow histórico de deploy aceitava apenas um CI bem-sucedido disparado por push para `main` do próprio repositório. O runner baixava o artefato, importava a imagem e executava migrações, health check e smoke test em staging. A promoção comparava o ID local da imagem com a versão validada em staging. A concorrência do Actions e o lock do host evitavam alterações simultâneas.

Na configuração validada originalmente, o runner Linux de deploy conectava ao GitHub por HTTPS e era registrado somente no repositório enquanto privado, com o rótulo `lacrei-deploy`. O acesso ao Docker equivale a privilégios administrativos no host. O serviço usava `LACREI_STATE_DIR=/srv/lacrei/state` em uma pasta restrita fora do checkout.

## AWS e custo

Antes do provisionamento, o CloudShell confirmou Free Account Plan ativo, US$ 100,00 de créditos disponíveis e expiração em 18/02/2027. O console indicou elegibilidade para a AMI Amazon Linux 2023 x86_64 e a `t3.small` em São Paulo. A instância usa 8 GiB de gp3 criptografado, um IPv4 público, IMDSv2 e créditos de CPU em modo Standard. A estimativa de tabela é de aproximadamente US$ 14 em créditos em 14 dias, sem incluir tráfego. A conta permaneceu no plano gratuito. O GitHub Actions tem orçamento de US$ 0,00 com bloqueio de excedentes.

A EC2 em `sa-east-1` usa os nomes `staging.18-231-166-223.sslip.io` e `production.18-231-166-223.sslip.io`. O grupo de segurança aceita HTTPS e HTTP para redirecionamento e ACME. A porta SSH recebe conexões somente do IP da estação administrativa. O PostgreSQL, o Gunicorn e o Docker permanecem nas redes internas.

Inicie o proxy com os nomes DNS públicos, `ACME_MODE=public_tls`, `EDGE_BIND=0.0.0.0`, `EDGE_HTTP_PORT=80` e `EDGE_HTTPS_PORT=443`. O Caddy obtém certificados públicos quando os domínios e portas estão acessíveis. Use somente dados fictícios. A implantação local usa a CA interna do Caddy.

A janela da demonstração AWS é de 14 dias a partir da confirmação de que staging e produção estão publicados e passam nas verificações externas. Registre a data de publicação validada e a data de encerramento então. O prazo é operacional e não configura encerramento automático.

Publicação validada em **07/12/2026**. Encerramento previsto em **21/12/2026**, no horário de Fortaleza.

Ao encerrar a demonstração AWS, desative o workflow e remova o runner. Com autorização para remover os recursos, encerre a EC2, verifique e remova volumes, snapshots e IPs reservados dedicados à demonstração e remova os registros DNS. Confira os recursos remanescentes e o painel de cobrança da conta.

[Planos AWS](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) · [Elegibilidade EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html) · [Segurança de runners](https://docs.github.com/en/actions/reference/security/secure-use)

## Publicação da correção de autorização

Em **10/12/2026**, o GitHub Actions aprovou o commit `aae311668f898a1bc57ffc06c3370eaf3fdfb8aa`. O CI executou Ruff, verificação de formatação, migrações, OpenAPI e **35 testes em PostgreSQL, com 98% de cobertura**, antes de construir a imagem. [Execução do CI](https://github.com/KamillyFer-8/lacrei-health-api/actions/runs/48626242681)

A imagem do CI foi transferida via SSH com verificação de integridade. Antes da migração `professionals.0002_healthprofessional_owner`, cada banco recebeu um backup separado em formato personalizado do PostgreSQL, armazenado no volume criptografado da instância. Os dois arquivos passaram pela verificação de leitura com `pg_restore` e receberam SHA-256. As contagens de profissionais e consultas foram conferidas antes e depois da migração.

Staging passou pelos testes funcionais antes da promoção. Os dois ambientes ficaram saudáveis, com HTTPS ativo e a mesma imagem `sha256:811b594664a5b186b7a72ec56c21dd9607f6fe97d3d490d9a23492574a2230f3`. As verificações confirmaram saúde, Swagger, schema, exigência de JWT, emissão e renovação de token, CRUDs com duas contas fictícias, bloqueio de acesso a registros de outra conta e simulação de pagamento. As contas e os dados criados para a validação foram removidos. [Staging](https://staging.18-231-166-223.sslip.io/api/docs/) · [Produção demonstrativa](https://production.18-231-166-223.sslip.io/api/docs/)

Antes da publicação, o console confirmou o Free Account Plan ativo, com **US$ 97,34** de créditos restantes. A publicação usou a EC2 existente, com deploy automático desativado e sem runner dedicado conectado ao repositório.

## Rollback

Para a correção de autorização, só use imagens que já contenham o isolamento por conta. O primeiro release corrigido deixa a segunda linha do arquivo de estado vazia. Em caso de falha sem uma imagem corrigida disponível, mantenha o ambiente afetado em manutenção até validar a recuperação com a correção.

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

## Riscos da topologia EC2 compartilhada

Os projetos Compose separam containers, redes, bancos, volumes e credenciais. Caddy publica HTTPS e restringe o encaminhamento aos serviços da API. Essa separação lógica usa a mesma instância, kernel, disco e ponto de entrada. A tabela considera tanto a implantação demonstrativa validada quanto os limites desse desenho.

| Risco | Mitigação existente | Risco residual | Redução com ECS/Fargate e RDS |
| --- | --- | --- | --- |
| Falha da instância, disco ou proxy | Health checks da aplicação e do banco, política de reinício e smoke test | Falha do host, da zona ou do proxy afeta ambos os ambientes | Serviços separados e produção distribuída em zonas quando necessário, com ALB e RDS Multi-AZ se o objetivo de disponibilidade justificar |
| Competição por recursos | Bancos e volumes separados e rotação de logs | Staging ainda pode pressionar CPU, RAM, I/O e espaço em disco de produção | CPU e memória reservadas por tarefa, bancos independentes e capacidade medida por ambiente |
| Limites de isolamento de containers | Redes dedicadas, portas internas e credenciais distintas | Kernel, daemon Docker e acesso administrativo compartilhados | Tarefas Fargate, sub-redes e Security Groups dedicados, com VPCs separadas |
| Comprometimento do host | SSH limitado ao IP autorizado, IMDSv2, EBS criptografado e runner desvinculado do repositório público | Acesso privilegiado à EC2 pode atingir os dois ambientes e suas credenciais | IAM por serviço e ambiente, segredos e rede separados. Comprometimento da API ainda pode afetar os dados que ela acessa |
| Perda ou corrupção de dados | Volumes persistentes e procedimentos de backup descritos | Volume não substitui backup independente. O rollback da imagem não restaura o PostgreSQL | Backups automáticos, restauração pontual e testes periódicos de recuperação. RPO e RTO dependem de requisitos futuros |
| Manutenção e disponibilidade | Release com verificação de saúde e restauração da imagem anterior | Reinicialização ou manutenção do host pode interromper os dois ambientes | Tarefas replicadas e substituíveis em produção, manutenção gerenciada e alarmes. Falhas de aplicação e dependências ainda exigem resposta operacional |

## Proposta de evolução para ECS/Fargate e RDS

Proposta de arquitetura. A demonstração continua na EC2. Nenhum componente abaixo foi provisionado.

```mermaid
flowchart LR
    Client["Cliente"]
    GitHub["GitHub Actions"] -->|"OIDC e roles por ambiente"| ECR["ECR: imagem por commit e digest"]
    subgraph Stage["VPC staging"]
        AS["ALB HTTPS · sub-redes públicas"] --> FS["ECS/Fargate · sub-redes privadas"]
        FS -->|"PostgreSQL com TLS"| RS[("RDS PostgreSQL staging")]
    end
    subgraph Prod["VPC produção"]
        AP["ALB HTTPS · sub-redes públicas"] --> FP["ECS/Fargate · sub-redes privadas"]
        FP -->|"PostgreSQL com TLS"| RP[("RDS PostgreSQL produção")]
    end
    Client --> AS
    Client --> AP
    ECR --> FS
    ECR --> FP
    FS & FP --> CW["CloudWatch: logs, métricas e alarmes"]
    SM["Secrets Manager · segredos por ambiente"] --> FS & FP
    FP -.->|"HTTPS por saída controlada, se adotado"| External["API externa"]
```

- **Computação e isolamento.** Reutilizar a imagem Docker com Gunicorn em dois serviços ECS/Fargate. Manter VPCs, sub-redes, serviços, instâncias RDS, identidades e configuração separados. Em staging, uma tarefa e RDS Single-AZ podem bastar para validação. Em produção, avaliar tarefas em mais de uma zona e RDS Multi-AZ a partir de disponibilidade, carga medida e orçamento.
- **Rede e IAM.** Terminar TLS no ALB com ACM e encaminhar apenas ao Security Group das tarefas. Permitir PostgreSQL no Security Group do RDS somente a partir da API e da tarefa de migração. Configurar o endpoint RDS do ambiente como host e usar TLS com validação do hostname e da CA do RDS. Usar segredos distintos no Secrets Manager e separar a role de execução (ECR, logs e segredos injetados) da role da aplicação. Em tarefas sem IP público, prever endpoints privados do ECR, S3, CloudWatch e Secrets Manager conforme os serviços usados ou saída NAT controlada. Uma futura API externa, como Asaas, exige saída HTTPS própria. O mock atual funciona sem ela.
- **Entrega.** Usar GitHub Actions hospedado e credenciais temporárias via OIDC. Restringir a confiança por repositório e branch ou ambiente GitHub. Separar permissões de push no ECR, atualização ECS e `iam:PassRole` para as roles estritamente necessárias. Após CI, publicar a imagem versionada pelo commit e gravar seu digest. Atualizar staging primeiro e promover o mesmo digest para produção mediante aprovação.
- **Operação.** Usar `/health/` no target group, ajustar o tempo de estabilização e monitorar 5xx, latência, tarefas saudáveis, CPU/memória e conexões/armazenamento RDS no CloudWatch. Definir escalabilidade e retenção com dados reais. Configurar backups automáticos, testar restauração pontual em instância isolada e validar RPO/RTO antes de produzir compromissos operacionais.
- **Migração e rollback.** Inventariar versões, extensões e tamanho dos bancos. Ensaiar `pg_dump`/`pg_restore` com procedimento compatível com a versão de origem para cada ambiente e validar contagens, vínculos, permissões e isolamento. Pausar escritas na janela de corte e executar `manage.py migrate` uma vez em tarefa ECS avulsa do digest candidato, com role e credencial de migração próprias. Rodar smoke tests em staging e promover o digest validado. Para rollback de aplicação, selecionar a revisão anterior apenas se compatível com o schema e com os controles de autorização. O circuit breaker pode sinalizar falhas de implantação e restaurar revisões elegíveis, mas não reverte dados nem migrations. Recuperação do banco exige decisão própria e teste de restauração.
- **Custos.** Dimensionar vCPU/memória de Fargate, horas e capacidade do ALB, instâncias e armazenamento RDS, backups, ECR, logs do CloudWatch, Secrets Manager e saída de rede. NAT, endpoints privados e tráfego também entram na estimativa. Staging pode ter menor capacidade e retenção. Produção pode justificar redundância e retenção maior conforme metas operacionais. A estimativa depende de região, tráfego, disponibilidade e retenção definidos futuramente.

[Redes Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-task-networking.html) · [ALB no ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/alb.html) · [Restauração pontual no RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [Circuit breaker do ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [OIDC com AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) · [Preços Fargate](https://aws.amazon.com/fargate/pricing/) · [Preços RDS PostgreSQL](https://aws.amazon.com/rds/postgresql/pricing/)

### Corte seguro da versão com isolamento por proprietário

O deploy atual já executa migrations antes de ativar a imagem. O smoke test existente verifica disponibilidade, documentação e rejeição sem JWT. A validação de isolamento exige adicionalmente testar dois usuários autenticados em staging. Antes de uma futura publicação autorizada, preparar e testar a restauração do backup em ambiente isolado, colocar a API em manutenção no proxy, aplicar a migration e validar o bloqueio dos registros legados sem proprietário. Só reabrir o tráfego após os testes autenticados. Atribuições de propriedade exigem verificação administrativa de cada registro.

O script legado pode restaurar automaticamente a imagem anterior se a ativação falhar. Na primeira transição, manter o bloqueio no proxy inclusive durante essa recuperação. Uma imagem anterior à correção continua compatível com a coluna nullable, mas volta a expor registros entre usuários. Prefira manter a API em manutenção e corrigir a versão atual ou recuperar uma imagem que já aplique a política e seja compatível com o schema. Valide restauração de backup separadamente e considere gravações posteriores ao backup antes de usá-lo.
