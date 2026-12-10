# Lacrei Saúde API

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2_LTS-092E20?style=flat-square&logo=django)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-Cloud-FF9900?style=flat-square)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![Coverage](https://img.shields.io/badge/Coverage-98%25-22C55E?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-35_passed-22C55E?style=flat-square)

API RESTful para gerenciamento de profissionais da saúde e consultas médicas, desenvolvida como implementação independente do desafio técnico da Lacrei Saúde.

A **autorização em nível de objeto** isola profissionais, consultas e simulações de pagamento por conta. A suíte atual tem **35 testes aprovados e 98% de cobertura**. [Proposta AWS](docs/DEPLOYMENT.md#proposta-de-evolução-para-ecsfargate-e-rds) · [Proposta Asaas](docs/ASAAS.md#proposta-de-integração-real)

O projeto contempla segurança de APIs, integridade referencial, autenticação JWT, testes automatizados, documentação OpenAPI, containerização, CI/CD, implantação na AWS e uma integração demonstrativa com Asaas para split de pagamentos.

## Demonstração

A demonstração abre com **35 testes aprovados e 98% de cobertura**, verificados localmente com PostgreSQL.

![Demonstração da Lacrei Saúde API](docs/assets/demo.gif)

A demonstração foi gravada no Swagger de uma instância local, com Docker Compose e PostgreSQL isolado. Ela apresenta o cadastro de um profissional, a criação de uma consulta, a busca pelo ID do profissional e o split simulado pelo mock Asaas.

O fluxo gravado usa uma única conta autenticada.

### Ambientes AWS

| Ambiente | Acesso |
|---|---|
| Staging | [Swagger UI](https://staging.18-231-166-223.sslip.io/api/docs/) |
| Produção demonstrativa | [Swagger UI](https://production.18-231-166-223.sslip.io/api/docs/) |

A disponibilidade dos ambientes demonstrativos está prevista até **21/12/2026**, com encerramento manual.

A versão com isolamento por proprietário foi publicada e validada nos dois ambientes em **10/12/2026**. Os testes por HTTPS confirmaram emissão e renovação de JWT, CRUDs de profissionais e consultas, isolamento entre duas contas e pagamento simulado. [CI aprovado](https://github.com/KamillyFer-8/lacrei-health-api/actions/runs/48626242681) · [Evidências da publicação](docs/DEPLOYMENT.md#publicação-da-correção-de-autorização)

Os endpoints de negócio são protegidos por autenticação JWT. A execução local permite criar credenciais próprias e reproduzir todas as funcionalidades.

## Resultados

| Indicador | Resultado |
|---|---|
| Testes automatizados | 35 aprovados |
| Cobertura de código | 98% |
| Cobertura exigida | 70% |
| Banco de dados nos testes | PostgreSQL |
| Ambientes de implantação | Staging e produção demonstrativa |
| Documentação da API | Swagger / OpenAPI |
| Integração de pagamentos | Asaas Mock |
| Automação de entrega | GitHub Actions |

Na auditoria local, a aplicação alcançou uma cobertura de código 28 pontos percentuais acima do mínimo exigido pelo desafio.

## Funcionalidades

- CRUD completo de profissionais da saúde.
- CRUD completo de consultas médicas.
- Relacionamento entre profissionais e consultas por chave estrangeira.
- Busca de consultas pelo ID do profissional.
- Autenticação JWT.
- Sanitização e validação dos dados.
- Proteção contra SQL Injection.
- Controle de origens por CORS.
- Logs de acesso e erros.
- Documentação interativa com Swagger.
- Simulação de cobrança e split de pagamentos com Asaas.
- Pipeline CI/CD com lint, testes, cobertura e build.
- Implantação em staging e produção demonstrativa.
- Estratégia de rollback baseada em imagens Docker versionadas.

## Stack tecnológica

| Camada | Tecnologias |
|---|---|
| Back-End | Python 3.13, Django 5.2 LTS, Django REST Framework |
| Persistência | PostgreSQL, Django ORM |
| Segurança | Simple JWT, CORS, validação por serializers |
| Dependências | Poetry |
| Qualidade | Ruff |
| Testes | APITestCase, Coverage.py |
| Documentação | Swagger, OpenAPI |
| Servidor | Gunicorn |
| Containerização | Docker, Docker Compose |
| Cloud | AWS |
| CI/CD | GitHub Actions |
| Pagamentos | Asaas Mock |

## Arquitetura

A aplicação utiliza uma arquitetura monolítica modular, separando as responsabilidades de gerenciamento de profissionais, consultas e integração de pagamentos.

O Django REST Framework centraliza a exposição dos endpoints, autenticação, serialização e validação dos dados. O Django ORM realiza a comunicação com PostgreSQL, garantindo integridade referencial.

```mermaid
flowchart TD
    Client["Cliente / Swagger UI"] --> Proxy["Proxy reverso / HTTPS"]
    Proxy --> API["Django REST Framework / Gunicorn"]

    API --> Auth["JWT"]
    API --> Professionals["Profissionais"]
    API --> Appointments["Consultas"]
    API --> Payments["Pagamentos"]

    Professionals --> ORM["Django ORM"]
    Appointments --> ORM
    Payments --> ORM
    ORM --> DB[("PostgreSQL")]

    Payments --> Mock["Asaas Mock"]
```

### Modelagem relacional

```mermaid
erDiagram
    HEALTH_PROFESSIONAL ||--o{ APPOINTMENT : possui
    AUTH_USER |o--o{ HEALTH_PROFESSIONAL : controla

    HEALTH_PROFESSIONAL {
        bigint id PK
        int owner_id FK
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

Um profissional pode possuir múltiplas consultas, enquanto cada consulta está obrigatoriamente vinculada a um profissional.

O profissional criado pela API recebe o usuário autenticado como proprietário. A consulta herda a propriedade do profissional. A coluna é opcional no banco para preservar registros legados.

A tentativa de excluir um profissional com consultas vinculadas retorna HTTP `409 Conflict`, preservando a integridade dos registros relacionados.

## Estrutura do repositório

```text
lacrei-health-api/
├── .github/
│   └── workflows/
├── apps/
├── config/
├── deploy/
├── docs/
│   ├── assets/
│   │   └── demo.gif
│   ├── ASAAS.md
│   ├── DEPLOYMENT.md
│   ├── DEVELOPMENT.md
│   └── ROADMAP.md
├── .env.example
├── Dockerfile
├── compose.yaml
├── manage.py
├── pyproject.toml
├── poetry.lock
└── README.md
```

- `apps/`: módulos de profissionais, consultas, pagamentos e funcionalidades compartilhadas.
- `config/`: configurações da aplicação, URLs e WSGI.
- `deploy/`: configuração de implantação, proxy reverso, smoke tests e scripts de release.
- `.github/workflows/`: automação de integração e entrega contínua.
- `docs/`: requisitos, decisões técnicas, integração Asaas e documentação operacional.

## Execução local

### Clonando o repositório

O repositório é público e pode ser clonado sem autenticação.

```bash
git clone https://github.com/KamillyFer-8/lacrei-health-api.git
cd lacrei-health-api
```

### Com Docker

Pré-requisitos:

- Docker.
- Docker Compose.

No PowerShell, copie o arquivo de configuração:

```powershell
Copy-Item .env.example .env
```

Configure as variáveis de ambiente conforme necessário e execute:

```powershell
docker compose build
docker compose run --rm api python manage.py migrate
docker compose run --rm api python manage.py createsuperuser
docker compose up -d --wait
```

O PostgreSQL utiliza armazenamento persistente e permanece na rede interna dos containers.

### Sem Docker

Pré-requisitos:

- Python 3.13.
- Poetry.
- PostgreSQL.

Crie um banco de desenvolvimento e um usuário PostgreSQL com as permissões necessárias.

Para executar os testes, o usuário também deverá possuir permissão para criar o banco temporário de testes.

Configure o ambiente:

```powershell
Copy-Item .env.example .env
```

Ajuste os parâmetros de conexão no arquivo `.env`.

Instale as dependências e execute a aplicação:

```powershell
poetry sync
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

### Endereços locais

| Serviço | URL |
|---|---|
| Aplicação | http://127.0.0.1:8000 |
| Swagger | http://127.0.0.1:8000/api/docs/ |
| OpenAPI | http://127.0.0.1:8000/api/schema/ |
| Health check | http://127.0.0.1:8000/health/ |

A criação de usuários é administrativa e interativa. Não existe cadastro público irrestrito de contas.

## Variáveis de ambiente

Utilize `.env.example` como referência.

| Variável | Descrição |
|---|---|
| `DJANGO_ENV` | Ambiente da aplicação |
| `DJANGO_DEBUG` | Modo de depuração |
| `DJANGO_SECRET_KEY` | Chave secreta |
| `DJANGO_ALLOWED_HOSTS` | Hosts autorizados |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Origens CORS autorizadas |
| `POSTGRES_DB` | Nome do banco |
| `POSTGRES_USER` | Usuário PostgreSQL |
| `POSTGRES_PASSWORD` | Senha PostgreSQL |
| `POSTGRES_HOST` | Host PostgreSQL |
| `POSTGRES_PORT` | Porta PostgreSQL |
| `API_PORT` | Porta do ambiente Docker local |

Hosts e origens permitidas são configurados por listas separadas por vírgula. As origens CORS devem incluir esquema e porta, quando aplicável.

Utilize credenciais exclusivas por ambiente e não versione segredos.

## Autenticação

Os endpoints de negócio utilizam autenticação JWT.

| Token | Validade |
|---|---|
| Access token | 15 minutos |
| Refresh token | 24 horas |

Obtenha os tokens enviando uma requisição:

```http
POST /api/v1/auth/token/
Content-Type: application/json
```

```json
{
  "username": "usuario",
  "password": "sua_senha"
}
```

Utilize o token de acesso nas requisições protegidas:

```http
Authorization: Bearer <access_token>
```

Para renovar o token de acesso:

```http
POST /api/v1/auth/token/refresh/
Content-Type: application/json
```

```json
{
  "refresh": "<refresh_token>"
}
```

Na interface Swagger, utilize a opção **Authorize** para autenticar as requisições.

## Endpoints

### Autenticação

| Método | Endpoint | Operação |
|---|---|---|
| POST | `/api/v1/auth/token/` | Obter tokens JWT |
| POST | `/api/v1/auth/token/refresh/` | Renovar token |

### Profissionais da saúde

| Método | Endpoint | Operação |
|---|---|---|
| GET | `/api/v1/professionals/` | Listar profissionais |
| POST | `/api/v1/professionals/` | Cadastrar profissional |
| GET | `/api/v1/professionals/{id}/` | Consultar profissional |
| PUT | `/api/v1/professionals/{id}/` | Atualizar |
| PATCH | `/api/v1/professionals/{id}/` | Atualizar parcialmente |
| DELETE | `/api/v1/professionals/{id}/` | Excluir |

Exemplo de cadastro:

```json
{
  "social_name": "Alex Silva",
  "profession": "Psicologia",
  "address": "Rua Exemplo, 100",
  "contact": "alex@example.test"
}
```

### Consultas médicas

| Método | Endpoint | Operação |
|---|---|---|
| GET | `/api/v1/appointments/` | Listar consultas |
| POST | `/api/v1/appointments/` | Cadastrar consulta |
| GET | `/api/v1/appointments/{id}/` | Consultar registro |
| PUT | `/api/v1/appointments/{id}/` | Atualizar |
| PATCH | `/api/v1/appointments/{id}/` | Atualizar parcialmente |
| DELETE | `/api/v1/appointments/{id}/` | Excluir |

Exemplo de cadastro:

```json
{
  "scheduled_at": "2026-12-15T14:00:00Z",
  "professional": 1
}
```

O campo `professional` deve corresponder ao identificador de um profissional existente.

Para buscar consultas vinculadas a um profissional:

```http
GET /api/v1/appointments/?professional_id=1
```

### Pagamentos e documentação

| Método | Endpoint | Operação |
|---|---|---|
| POST | `/api/v1/appointments/{id}/payments/` | Simular cobrança e split |
| GET | `/api/docs/` | Swagger UI |
| GET | `/api/schema/` | OpenAPI |
| GET | `/health/` | Verificar aplicação e banco |

As listagens retornam até 20 registros por página. As datas são representadas em UTC e os endpoints de negócio retornam JSON.

Operações de exclusão bem-sucedidas retornam HTTP `204 No Content`, respeitando o protocolo HTTP.

## Segurança

### Autorização por proprietário

A aplicação demonstrativa usa propriedade por conta. Cada usuário lista e manipula somente seus profissionais e as consultas a eles vinculadas, inclusive na simulação de pagamento. Essa política também vale para contas staff e superusuários. Ela descreve a escolha técnica desta demonstração.

O servidor define `owner` na criação e ignora o campo quando enviado pelo cliente. URLs de recursos alheios, legados sem proprietário ou inexistentes retornam `404`. O filtro de consultas devolve uma lista vazia quando não há vínculos visíveis. Profissionais ausentes ou fora do escopo produzem o mesmo erro de validação `400` ao vincular uma consulta. Registros legados permanecem no PostgreSQL à espera de atribuição administrativa autorizada.

A aplicação implementa mecanismos de proteção voltados aos requisitos do desafio:

- Autenticação JWT com expiração de tokens.
- Controle de acesso aos endpoints.
- Sanitização e validação de entradas.
- Proteção contra SQL Injection utilizando Django ORM.
- Configuração de CORS por allowlist.
- Limitação de requisições.
- Gerenciamento de credenciais por variáveis de ambiente.
- HTTPS nos ambientes publicados.
- PostgreSQL isolado na rede interna dos containers.
- Logs de acesso e erros.

Os logs registram duração da requisição, método HTTP, nome da rota e código de status para auxiliar no diagnóstico e monitoramento.

O desenvolvimento e a demonstração utilizam dados fictícios.

## Integração com Asaas

A integração demonstrativa simula a criação de uma cobrança vinculada a uma consulta médica e a distribuição dos valores por meio de split de pagamentos.

```mermaid
flowchart LR
    A["Consulta"] --> B["Solicitação de cobrança"]
    B --> C["Validação"]
    C --> D["Asaas Mock"]
    D --> E["Resultado do split"]
```

A utilização de um mock permite reproduzir e testar o fluxo sem depender de credenciais externas, contratar serviços ou realizar movimentações financeiras reais.

A proposta de integração, seus exemplos e limitações estão disponíveis em [docs/ASAAS.md](docs/ASAAS.md).

## Testes automatizados e qualidade

Os testes da API utilizam `APITestCase` e são executados com PostgreSQL.

A suíte contempla os fluxos de gerenciamento de profissionais e consultas, validações, autenticação, integridade referencial, tratamento de erros e integração demonstrativa de pagamentos.

Execute a suíte e valide a cobertura mínima:

```powershell
poetry run coverage run manage.py test
poetry run coverage report --fail-under=70
```

Resultado da validação local dos aprimoramentos:

```text
Testes aprovados: 35
Cobertura: 98%
Cobertura mínima exigida: 70%
```

Execute as demais verificações de qualidade:

```powershell
poetry run ruff check .
poetry run ruff format --check .
poetry run python manage.py makemigrations --check --dry-run
poetry run python manage.py spectacular --validate --fail-on-warn --file openapi.yaml
```

O pipeline utiliza a cobertura mínima de 70% como critério de validação.

A entrega original tinha 24 testes aprovados e 98% de cobertura. A suíte atual inclui acesso entre duas contas com JWT real e preservação dos dados durante a migration.

## CI/CD e infraestrutura AWS

O GitHub Actions automatiza as verificações da aplicação e o fluxo de entrega.

```mermaid
flowchart TD
    A["GitHub"] --> B["Ruff / Lint"]
    B --> C["Testes / Coverage"]
    C --> D["OpenAPI"]
    D --> E["Docker Build"]
    E -->|Push aprovado em main e deploy habilitado| F["AWS Staging"]
    F -->|Promoção manual da mesma imagem| G["AWS Produção demonstrativa"]
    F -.-> H["Rollback manual"]
    G -.-> H
```

O pipeline executa:

1. Instalação das dependências.
2. Lint e verificação de formatação.
3. Verificação de migrações.
4. Testes com PostgreSQL.
5. Validação da cobertura mínima.
6. Validação OpenAPI.
7. Build Docker.

O fluxo de implantação promove para produção a mesma imagem validada em staging, garantindo consistência entre os artefatos utilizados nos ambientes.

### Ambientes

- **Staging:** ambiente destinado à validação das versões.
- **Produção demonstrativa:** ambiente destinado à apresentação da versão estável.

A implantação utiliza containers Docker, Gunicorn e proxy reverso com HTTPS.

### Rollback

A estratégia de rollback utiliza a restauração da imagem Docker estável anterior, permitindo recuperar uma versão previamente validada.

Os procedimentos de implantação, verificação, recuperação e as limitações operacionais estão disponíveis em [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Decisões técnicas

| Decisão | Justificativa |
|---|---|
| Arquitetura monolítica modular | Separação de responsabilidades sem complexidade desnecessária |
| Django REST Framework | Recursos consolidados para APIs REST |
| PostgreSQL | Persistência relacional e integridade referencial |
| Exclusão protegida | Preservação das consultas vinculadas |
| JWT | Controle de acesso aos endpoints |
| Docker Compose | Reprodutibilidade do ambiente |
| Asaas Mock | Demonstração funcional sem transações reais |
| Swagger | Documentação interativa |
| GitHub Actions | Automação de qualidade e entrega |
| Imagens Docker versionadas | Consistência entre ambientes e recuperação de versões |

## Documentação complementar

| Documento | Conteúdo |
|---|---|
| [ROADMAP.md](docs/ROADMAP.md) | Requisitos, critérios de aceite e evidências |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | Decisões, erros encontrados, soluções e melhorias propostas |
| [ASAAS.md](docs/ASAAS.md) | Proposta de integração e split de pagamentos |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Infraestrutura AWS, CI/CD, deploy e rollback |

## Autoria

**Kamilly Ferreira Araújo**

GitHub: https://github.com/KamillyFer-8

Projeto desenvolvido como implementação independente do desafio técnico da Lacrei Saúde, com foco em qualidade de código, segurança de dados, boas práticas de desenvolvimento e preparação para produção.

Este projeto não constitui uma aplicação oficial ou homologada pela Lacrei Saúde.
