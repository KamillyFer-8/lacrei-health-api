# Lacrei Saúde API

Implementação independente do desafio técnico da Lacrei Saúde. A API gerencia profissionais da saúde e consultas vinculadas a esses profissionais. O fluxo demonstrativo do Asaas simula um split de pagamento para uma consulta.

## Projeto

Python 3.13, Django 5.2 LTS, Django REST Framework, PostgreSQL, Poetry, Simple JWT, Ruff, Coverage.py, Gunicorn, Docker e GitHub Actions. Há uma aplicação Django modular, com PostgreSQL como fonte de dados. `HealthProfessional` tem relação de um para muitos com `Appointment`. O ORM preserva a integridade da chave estrangeira, e a API retorna HTTP 409 ao tentar excluir um profissional com consultas vinculadas.

- `apps/` reúne profissionais, consultas, pagamentos e funcionalidades compartilhadas.
- `config/` reúne URLs, WSGI e configurações ligadas ao ambiente.
- `deploy/` reúne Compose para implantação, proxy, smoke test e script de release.
- `.github/workflows/` reúne os workflows de verificação e entrega.
- `docs/` registra requisitos, decisões, Asaas e operação.

## Setup local sem Docker

Instale Python 3.13, Poetry e PostgreSQL. Crie um banco de desenvolvimento e um usuário com senha e permissão sobre esse banco. Para executar testes, conceda ao usuário de desenvolvimento permissão para criar o banco temporário de teste. Copie `.env.example` para `.env` e ajuste os dados de conexão.

```powershell
Copy-Item .env.example .env
poetry sync
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

O comando de criação é administrativo e interativo. Os endpoints usam contas ativas gerenciadas pelo operador. A aplicação abre em `http://127.0.0.1:8000`.

## Setup local com Docker

Use Docker com Compose. A API do ambiente de desenvolvimento publica a porta 8000 em loopback. O PostgreSQL usa volume persistente e fica na rede interna.

```powershell
Copy-Item .env.example .env
docker compose build
docker compose run --rm api python manage.py migrate
docker compose run --rm api python manage.py createsuperuser
docker compose up -d --wait
```

## Configuração

| Variáveis | Finalidade |
| --- | --- |
| `DJANGO_ENV`, `DJANGO_DEBUG` | Selecione desenvolvimento, teste, staging ou produção e ajuste o debug local. |
| `DJANGO_SECRET_KEY` | Chave secreta. Configure uma chave forte e exclusiva por ambiente implantado. |
| `DJANGO_ALLOWED_HOSTS` | Hosts aceitos, separados por vírgula. |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Origens autorizadas, com esquema e porta quando aplicável, separadas por vírgula. O valor vazio desativa o CORS. |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | Conexão PostgreSQL. O Compose resolve o banco pelo hostname interno. |
| `API_PORT` | Porta de loopback opcional no Compose de desenvolvimento. |

## Uso da API

Envie o usuário e a senha em JSON para `POST /api/v1/auth/token/`. Use o token de acesso no cabeçalho `Authorization: Bearer <access>`. O token de acesso dura 15 minutos. O token de renovação dura um dia e pode ser enviado a `POST /api/v1/auth/token/refresh/`.

| Rota | Operações |
| --- | --- |
| `/api/v1/professionals/` | GET paginado e POST. Campos obrigatórios `social_name`, `profession`, `address` e `contact`. |
| `/api/v1/professionals/{id}/` | GET, PUT, PATCH e DELETE. Exclusão protegida retorna 409. |
| `/api/v1/appointments/` | GET paginado e POST com `scheduled_at` em ISO 8601 e `professional` com o ID do profissional. Use `?professional_id=<id>` para filtrar. |
| `/api/v1/appointments/{id}/` | GET, PUT, PATCH e DELETE. |
| `/api/v1/appointments/{id}/payments/` | POST para simular cobrança e split. |
| `/api/docs/` e `/api/schema/` | Swagger e OpenAPI. Use **Authorize** no Swagger e informe o token de acesso. |
| `/health/` | GET para verificar aplicação e conexão ao banco. |

Datas são renderizadas em UTC e listagens retornam até 20 registros por página. Respostas dos endpoints de negócio são JSON. Exclusões bem-sucedidas retornam HTTP 204 sem corpo. Os logs incluem duração, método, nome da rota e status. JWT, validação por serializers, ORM, allowlist de CORS, limites de requisição e HTTPS no proxy protegem as rotas de negócio.

## Testes e verificação

```powershell
poetry run ruff check .
poetry run ruff format --check .
poetry run python manage.py makemigrations --check --dry-run
poetry run coverage run manage.py test
poetry run coverage report --fail-under=70
poetry run python manage.py spectacular --validate --fail-on-warn --file openapi.yaml
```

Na auditoria local, 24 testes passaram com PostgreSQL e a cobertura de código da aplicação foi de 98%. O relatório exige pelo menos 70%.

## Implantação e decisões

O CI executa lint, formatação, testes, cobertura, validação OpenAPI e build Docker. O fluxo de release usa a mesma imagem validada em staging para produção e restaura a imagem estável anterior caso seja necessário. Consulte [implantação e rollback](docs/DEPLOYMENT.md) para executar o fluxo e ver a situação da AWS.

A demonstração AWS está prevista até **21/12/2026**. [Swagger de staging](https://staging.18-231-166-223.sslip.io/api/docs/) · [Swagger de produção demonstrativa](https://production.18-231-166-223.sslip.io/api/docs/)

Consulte o [roteiro e evidências](docs/ROADMAP.md), a [demonstração Asaas](docs/ASAAS.md) e as [decisões e limitações](docs/DEVELOPMENT.md).
