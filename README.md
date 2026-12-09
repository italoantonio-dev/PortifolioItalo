# Ítalo Antonio — Applied AI Engineering

Portfólio pessoal com foco em engenharia aplicada de IA, agentes, MCP, integração com sistemas empresariais, dados e automação.

## Posicionamento

Applied AI Engineering / Portfolio. O posicionamento descreve uma direção profissional e projetos independentes em construção. Não afirma experiência de produção com clientes nem certificações não comprovadas.

## Identidade visual — Design System A+ V3

- Carbon: #101412
- Forest: #103D2B
- Emerald: #24C875
- Mint: #B9EDC7
- Ivory: #F2F1EB
- Títulos: Manrope / Space Grotesk
- Texto: Inter
- Código: JetBrains Mono

## Projetos apresentados

1. Agent Memory MCP — 34 testes aprovados e 2 testes DEV opcionais ignorados. Os testes unitários usam repositório em memória; isso não comprova RLS em banco ativo.
2. Enterprise ERP MCP — ferramentas de leitura allowlisted sobre dados sintéticos e propostas de alteração sujeitas à revisão humana; 11 testes históricos aprovados. Não conectado a ERP produtivo.
3. ITAVEM First Agent — laboratório experimental de agentes e ferramentas.
4. Email Intelligence MCP — pipeline em desenvolvimento; demonstrações públicas devem usar dados sintéticos e conteúdo sanitizado.
5. Multi-Agent Platform — arquitetura e prototipação de orquestração, responsabilidades e permissões.
6. Self-Hosted AI Infrastructure — laboratório pessoal com Linux, containers, VMs e acesso remoto; não é serviço de produção.

## Portfolio Intelligence — Fase 1

Esta branch acrescenta um formulário de contato com consentimento explícito e uma API FastAPI preparada para persistir leads em PostgreSQL. Redis aplica limitação temporária de envios; o identificador técnico derivado do IP não é gravado no PostgreSQL.

- A API não está publicada nesta fase.
- A URL da API permanece vazia no metadado portfolio-api-url do HTML. O formulário informa que o envio online ainda está em preparação e oferece o e-mail direto.
- O serviço Docker não publica portas no host e mantém API, PostgreSQL e Redis em uma rede interna.
- Não há analytics, cookies de marketing ou rastreamento de visitantes nesta fase.
- Antes de ativar a captação pública: definir domínio e TLS, integrar um proxy reverso aprovado, configurar backup externo automatizado e testar restauração.

Veja backend/README.md e privacy.html.

## Princípios de publicação

- Não publicar credenciais, tokens, mensagens privadas, dados de clientes ou código corporativo.
- Usar dados sintéticos ou públicos com licença compatível nas demonstrações.
- Não apresentar protótipo como produção.
- Não declarar segurança, RLS ou isolamento como comprovados sem teste no ambiente correspondente.
- Informar estágio, evidência, limitações e próximos passos em cada case.

## Executar o site localmente

Abra index.html no navegador ou use Live Server. As fontes Google Fonts são carregadas pela internet; existem fontes alternativas.

## Executar a API localmente

Siga as instruções em backend/README.md. Nunca versionar o arquivo backend/.env.

## Branches e publicação

- main: versão pública do GitHub Pages.
- feature/portfolio-intelligence-v1: formulário e serviço de captação em revisão.
- Esta branch não deve ser mesclada até revisão visual, execução dos testes e decisão sobre a exposição pública da API.
