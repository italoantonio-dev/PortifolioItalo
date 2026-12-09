# Portfolio Intelligence API — Fase 1

API de captação de contatos do portfólio. Esta versão recebe solicitações explícitas, valida os campos no servidor e grava os contatos em PostgreSQL.

## Componentes

- FastAPI / Python 3.12: API HTTP.
- PostgreSQL 16: armazenamento dos contatos e do consentimento.
- Redis 7: limite temporário de cinco envios por identificador de origem a cada hora.
- Docker Compose: execução reproduzível em rede interna.

## Segurança implementada

- Sem portas publicadas no Compose principal: a API usa somente a rede privada do Compose.
- PostgreSQL e Redis não expõem portas.
- O IP de origem é transformado por HMAC para formar a chave de rate limit; a chave expira após uma hora e o IP bruto não é gravado no PostgreSQL.
- Usuário de banco separado para a API, sem privilégios de superusuário.
- Honeypot invisível para reduzir spam automatizado.
- CORS restrito ao GitHub Pages do portfólio e aos endereços locais de desenvolvimento.
- Validação de tamanho e tipo de campos no servidor.
- Consultas SQL parametrizadas.
- Consentimento obrigatório e versão do aviso gravada junto ao contato.
- Respostas de validação não ecoam o conteúdo enviado.
- Processo da API sem root, filesystem somente leitura, sem capabilities e com limites de recursos.

## Executar localmente

1. Copie .env.example para .env.
2. Gere valores aleatórios longos e URL-safe para POSTGRES_PASSWORD, APP_DB_PASSWORD, REDIS_PASSWORD e RATE_LIMIT_SECRET. Não reutilize senhas de outros serviços.
3. Execute docker compose -f compose.yaml -f compose.dev.yaml up --build -d.
4. Verifique http://127.0.0.1:8000/healthz. O override de desenvolvimento publica a API somente em loopback.
5. Execute os testes com pytest depois de instalar requirements-dev.txt.

O Compose principal não publica nenhuma porta no host. Não use o arquivo compose.dev.yaml na VPS.

## Configurar o site

O formulário lê a URL base da API do elemento meta portfolio-api-url em index.html. O valor está vazio intencionalmente nesta branch. Depois de aprovar domínio, HTTPS e proxy reverso, informe somente a origem HTTPS da API e mantenha essa origem na variável CORS_ORIGINS.

Enquanto a URL estiver vazia, o site informa que a captação online está em preparação e direciona o visitante ao e-mail direto. Nenhum envio é descartado silenciosamente.

## Implantação na VPS

A política atual da infraestrutura ITAVEM mantém serviços e bancos em redes privadas, sem portas públicas de Docker. Não publique PostgreSQL, Redis ou a API diretamente. A implantação pública depende de um proxy reverso/TLS aprovado ou de um túnel de acesso público controlado, conectado à rede privada do serviço.

Antes de receber contatos reais, são bloqueadores:
- escolher e validar domínio e certificado TLS;
- integrar o proxy sem expor portas de banco ou Redis;
- configurar backup automatizado com cópia externa;
- executar e documentar um teste real de restauração;
- definir prazo operacional de retenção e rotina de exclusão;
- validar CORS e rate limit atrás do proxy real.

## Testes

Instale requirements-dev.txt e execute pytest a partir desta pasta. Os testes atuais cobrem validação e normalização do payload; ainda não substituem testes de integração com PostgreSQL, Redis e proxy real.

## Limites desta fase

Não há painel administrativo, analytics de visitantes, notificações por e-mail/Telegram ou exportação de contatos nesta fase. O endpoint não possui leitura pública de leads. Esses recursos serão adicionados somente com autenticação e autorização apropriadas.
