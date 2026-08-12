# GGMAX AI (ACLP)

Aplicação de licenciamento para uso do **Claude Code** com provedores de IA próprios (NVIDIA NIM, OpenRouter, Gemini), permitindo que usuários utilizem o Claude Code sem depender diretamente da API oficial da Anthropic.

## Sobre o projeto

O GGMAX AI nasceu como projeto pessoal com o objetivo de oferecer planos de acesso (Starter/Mensal) a um proxy que conecta o Claude Code a diferentes provedores de IA. O produto é composto por dois repositórios:

- **[aclp-frontend](.)** — Landing page e área de venda/gestão de licenças, construída em **Next.js/TypeScript**, hospedada na Vercel.
- **[aclp-backend](.)** — Proxy em **Python** que intermedia as requisições do Claude Code para os provedores de IA configurados, hospedado no Railway.

## Base e customizações

O backend partiu do projeto open-source **[Free Claude Code](https://github.com/Alishahryar1)**, de autoria de Alishahryar1, como ponto de partida para a lógica de proxy. A partir dele, foram feitas customizações e extensões próprias, incluindo:

- Sistema de **licenciamento e autenticação** de usuários, com planos pagos.
- Integração com **múltiplos provedores de IA** (NVIDIA NIM, OpenRouter, Gemini), com lógica de fallback entre eles.
- Suporte a **function/tool calling**, permitindo que o modelo acione ferramentas externas durante a execução.
- Camada de **busca semântica com embeddings** e banco de dados vetorial, para enriquecer o contexto das respostas.
- Integração via **MCP (Model Context Protocol)**, conectando o proxy a ferramentas e fontes de dados externas.
- Deploy e infraestrutura em nuvem (Railway para o backend, Vercel para o frontend).

Sendo transparente: a base do proxy backend não foi escrita do zero — partiu de um projeto open-source existente, sobre o qual foram construídas as funcionalidades acima. O frontend (landing page, fluxo de licenciamento e UI) foi desenvolvido internamente em Next.js/TypeScript.

## Stack técnica

| Camada | Tecnologias |
|---|---|
| Frontend | Next.js, TypeScript, React, Vercel |
| Backend | Python, FastAPI, PostgreSQL |
| IA | NVIDIA NIM, OpenRouter, Gemini, MCP, embeddings/vector DB, tool calling |
| Infra | Railway (backend), Vercel (frontend), Git/GitHub |

## Autores

Projeto pessoal desenvolvido em dupla (Benjamim Muniz da Silva e João Cardozo Silva).
