# Roteiro do desafio

## Etapa 01 — Ambiente Windows

| Verificação | Estado | Evidência |
| --- | --- | --- |
| Windows e capacidade | Verificado | Windows 11 Home Single Language 64 bits, 26H2 (build 26300), 7,74 GiB de RAM utilizável, 0,83 GiB livre na medição e 16,5 GiB livres em C:. |
| Virtualização e WSL 2 | Validado | As propriedades CIM retornaram `False` para virtualização e SLAT. O teste funcional `wsl -d Ubuntu -- uname -m` retornou `x86_64` com Ubuntu registrado em WSL 2 (2.7.11.0). |
| Git | Validado | `git --version` retornou 2.55.0.windows.4. A pasta inicial estava vazia e sem repositório Git. |
| Python | Validado | `python --version` retornou 3.13.3. |
| Poetry | Validado | Instalado no perfil com `uv tool install --python 3.13 --default-index https://pypi.org/simple poetry`. O executável retornou 2.5.2. |
| PostgreSQL | Serviço validado | `psql --version` retornou 19.0 e `pg_isready -h 127.0.0.1` confirmou serviço disponível. A conexão autenticada do projeto fica para a etapa 02. |
| Docker Desktop, Compose e container de teste | Validado | Instalador oficial por usuário com WSL 2. Desktop 4.102.0, Engine 29.10.1 e Compose 5.8.1. `docker run --rm hello-world` retornou `Hello from Docker!`. |

As quatro páginas da proposta foram lidas, incluindo a tabela de aceite da página 4. A tabela exige CRUD com busca por profissional, segurança, Docker com PostgreSQL, lint/testes/build, cobertura mínima de 70% e README com rollback. Deploy público, documentação da API e integração Asaas aparecem como opcionais na tabela. O pedido também inclui a implementação desses itens dentro do limite de R$ 0,00 e a demonstração de rollback.


## Etapas 02 a 08

| Etapa | Entrega |
| --- | --- |
| 02 | Modelagem, estrutura Django e ambiente reproduzível |
| 03 | CRUDs e busca de consultas |
| 04 | Segurança e autenticação |
| 05 | Proposta e mock Asaas |
| 06 | Cobertura e documentação da API |
| 07 | CI/CD, deploy e rollback |
| 08 | Documentação final e auditoria |

## Matriz de requisitos

| ID | Descrição | Classificação original | Etapa | Status | Evidência |
| --- | --- | --- | --- | --- | --- |
| RF01 | CRUD de profissionais | Obrigatório | 3 | Implementado e validado | Testes de profissionais |
| RF02 | Nome social, profissão, endereço e contato | Obrigatório | 3 | Implementado e validado | Model e serializer de profissionais |
| RF03 | CRUD de consultas | Obrigatório | 3 | Implementado e validado | Testes de consultas |
| RF04 | Data obrigatória e chave estrangeira | Obrigatório | 3 | Implementado e validado | Migração de consultas e teste de integridade |
| RF05 | Busca pelo ID do profissional | Obrigatório | 3 | Implementado e validado | Testes de filtro válido, vazio e inválido |
| RF06 | JSON nos endpoints de negócio | Obrigatório | 3 | Implementado e validado | APITestCase de respostas de sucesso e erro |
| SEG01 | Sanitização de texto e preservação de acentos | Obrigatório | 4 | Implementado e validado | PlainTextField e testes |
| SEG02 | Validação de tipos, formatos e campos obrigatórios | Obrigatório | 4 | Implementado e validado | Serializers e APITestCase |
| SEG03 | Acesso parametrizado pelo ORM | Obrigatório | 4 | Implementado e validado | QuerySets e teste de preservação de texto |
| SEG04 | CORS com lista de origens e preflight | Obrigatório | 4 | Implementado e validado | Teste de origem permitida e bloqueada |
| SEG05 | Autenticação JWT e endpoints protegidos | Obrigatório | 4 | Implementado e validado | Testes de emissão, renovação, token inválido e expirado |
| SEG06 | Logs de acesso e erros sem dados sensíveis | Obrigatório | 4 | Implementado e validado | Teste de conteúdo dos logs e rotação no Compose |
| TEC01 | Python 3.13 | Obrigatório | 1 | Implementado e validado | Python 3.13.3 no Windows |
| TEC02 | Django 5.2 LTS | Obrigatório | 2 | Implementado e validado | Django 5.2.20 no lock e check |
| TEC03 | Django REST Framework | Obrigatório | 2 | Implementado e validado | DRF 3.18.3 no lock e APITestCase |
| TEC04 | Poetry e lockfile | Obrigatório | 2 | Implementado e validado | Poetry 2.5.2 e check do lock |
| TEC05 | PostgreSQL | Obrigatório | 2 | Implementado e validado | Migrações em cluster nativo isolado e no Compose |
| TEC06 | Docker e imagem da aplicação | Obrigatório | 2 | Implementado e validado | Docker Desktop, hello-world e build da aplicação |
| TEC07 | GitHub Actions | Obrigatório | 7 | Implementado e validado | CI remoto aprovado no repositório privado |
| TEC08 | Ruff | Obrigatório | 2 | Implementado e validado | Lint e formatação aprovados |
| TEST01 | Uso de APITestCase | Obrigatório | 6 | Implementado e validado | Suite com PostgreSQL |
| TEST02 | Cobertura mínima de 70% | Obrigatório | 6 | Implementado e validado | 98% com Coverage.py |
| TEST03 | Testes do CRUD de profissionais | Obrigatório | 3 | Implementado e validado | apps/professionals/tests.py |
| TEST04 | Testes do CRUD de consultas | Obrigatório | 3 | Implementado e validado | apps/appointments/tests.py |
| TEST05 | Testes de erros, dados inválidos e ausentes | Obrigatório | 6 | Implementado e validado | APITestCase dos CRUDs, autenticação e mock |
| CI01 | Pipeline de lint | Obrigatório | 7 | Implementado e validado | Ruff e formatação passaram no CI remoto |
| CI02 | Pipeline de testes | Obrigatório | 7 | Implementado e validado | APITestCase com PostgreSQL e cobertura mínima passaram no CI remoto |
| CI03 | Pipeline de build | Obrigatório | 7 | Implementado e validado | Build Docker aprovado no CI remoto |
| CI04 | Deploy automatizado | Opcional | 7 | Implementado e validado | Deploy pelo Actions, promoção da imagem testada e rollback na EC2 |
| INF01 | Staging na AWS | Opcional | 7 | Implementado e validado | Health check HTTPS e teste funcional em staging público |
| INF02 | Produção demonstrativa na AWS | Opcional | 7 | Implementado e validado | Health check HTTPS e ID idêntico ao aprovado em staging |
| INF03 | Compose, rede, volume e banco | Obrigatório | 2 | Implementado e validado | Migrações e health check no Compose |
| DOC01 | README completo | Obrigatório | 8 | Implementado e validado | README com arquitetura, setup e operação |
| DOC02 | Setup sem Docker | Obrigatório | 8 | Implementado e validado | Poetry, Django e migrações no PostgreSQL nativo isolado |
| DOC03 | Setup Docker | Obrigatório | 8 | Implementado e validado | Build, migrações e containers ativos |
| DOC04 | Execução da API | Obrigatório | 8 | Implementado e validado | Smoke tests para aplicação, banco e autenticação |
| DOC05 | Execução dos testes com APITestCase | Obrigatório | 8 | Implementado e validado | Comandos reproduzidos em PostgreSQL |
| DOC06 | Justificativas técnicas | Obrigatório | 8 | Implementado e validado | README e DEVELOPMENT.md |
| DOC07 | Fluxo CI/CD e deploy | Obrigatório | 7 | Implementado e validado | DEPLOYMENT.md e demonstração local |
| DOC08 | Proposta de rollback | Obrigatório | 7 | Implementado e validado | DEPLOYMENT.md e release.sh |
| DOC09 | Registro dos erros encontrados | Obrigatório | 8 | Implementado e validado | DEVELOPMENT.md |
| DOC10 | Registro das decisões tomadas | Obrigatório | 8 | Implementado e validado | DEVELOPMENT.md |
| DOC11 | Registro das melhorias propostas | Obrigatório | 8 | Implementado e validado | DEVELOPMENT.md |
| BON01 | Mock de split Asaas | Bônus | 5 | Implementado e validado | Quatro testes da cobrança e do split |
| BON02 | Swagger e OpenAPI | Bônus | 6 | Implementado e validado | Schema sem avisos e testes da documentação |
| BON03 | Demonstração de rollback da imagem estável | Bônus | 7 | Implementado e validado | Staging local e staging AWS restauraram o ID estável e passaram no smoke test |

## Arquitetura e modelagem

```mermaid
flowchart LR
    Client[Cliente REST] --> API[Django REST Framework]
    API --> DB[(PostgreSQL)]
```

```mermaid
erDiagram
    HEALTH_PROFESSIONAL ||--o{ APPOINTMENT : atende
    HEALTH_PROFESSIONAL {
        bigint id PK
        string social_name
        string profession
        string address
        string contact
    }
    APPOINTMENT {
        bigint id PK
        datetime scheduled_at
        bigint professional_id FK
    }
```

Os módulos `professionals` e `appointments` terão ViewSets e serializers próprios. As coleções em `/api/v1/professionals/` e `/api/v1/appointments/` usam paginação, JSON e JWT. A consulta aceita `professional_id` positivo e o vínculo protege o profissional contra exclusão enquanto houver consultas. As validações preservam acentos e conferem tipos, obrigatoriedade e chaves estrangeiras.

Os testes de contrato usam APITestCase com PostgreSQL. A demonstração Asaas usa dados sintéticos. O CI valida lint, testes e imagem. A imagem aprovada em staging é promovida para produção e a anterior é mantida para rollback.

## Auditoria local

- `poetry check --lock`, `ruff check .`, `ruff format --check .`, `manage.py makemigrations --check --dry-run` e `manage.py migrate --noinput` concluíram com sucesso.
- `coverage run manage.py test` executou 24 testes com PostgreSQL. `coverage report --fail-under=70` retornou 98% (257 de 263 instruções).
- `manage.py spectacular --validate --fail-on-warn` concluiu sem avisos. O HTML e o JavaScript do Swagger responderam HTTP 200 via Caddy nos dois ambientes.
- O build da imagem, o lançamento dos containers, a promoção local e o rollback em staging foram executados. O PostgreSQL dos dois ambientes ficou saudável.
- O smoke test externo de staging obteve e renovou JWT, cadastrou profissional e consulta, filtrou pelo profissional, recebeu HTTP 201 com split simulado e verificou HTTP 409 antes da exclusão da consulta.
- O actionlint validou os dois workflows localmente, com o rótulo personalizado do runner declarado em `.github/actionlint.yaml`.
- A primeira execução do CI passou no repositório privado, com o bloqueio de excedentes do GitHub Actions em US$ 0,00. O deploy estava desativado nessa execução inicial.

## Auditoria AWS

- Staging e produção demonstrativa foram publicados via Caddy na EC2 em São Paulo. O Actions fez upload da imagem do CI, ativou staging e promoveu o mesmo ID para produção.
- O rollback manual do Actions restaurou a imagem anterior somente em staging. Os IDs dos dois containers foram verificados via SSH autenticado.
- A configuração foi criada no Free Account Plan com créditos, sem upgrade ou contratação de serviços pagos. A janela demonstrativa termina em 21/12/2026.
