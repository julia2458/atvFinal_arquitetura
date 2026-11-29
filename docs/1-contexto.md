# 1. Contexto

## Identificação

- **Instituição:** PUC-Campinas
- **Curso/turma:** Sistemas de Informação — 12452 — 2026-2
- **Disciplina:** Padrões e Arquitetura de Software
- **Professor:** Douglas Henrique Siqueira Abreu
- **Projeto:** EventFlow
- **Grupo:**
  - Guilherme Silveira Alves ([@guilherme-alvesz](https://github.com/guilherme-alvesz))
  - Isabelly Letícia Horschutz ([@horschutzisabelly](https://github.com/horschutzisabelly))
  - Júlia Damária Lupi ([@julia2458](https://github.com/julia2458))
  - Marcos Junior ([@devMarcos12](https://github.com/devMarcos12))
  - Maysa Gabrielle Rodrigues de Melo ([@maysa-melo](https://github.com/maysa-melo))

## Problema e para quem

Organizadores de eventos de médio porte (meetups técnicos, conferências de
curso, feiras universitárias) hoje dependem de planilhas e links avulsos de
formulário para vender ingressos, o que gera dois problemas recorrentes:
não há controle confiável de capacidade (overbooking) e não há como
diferenciar o preço por lote/categoria sem retrabalho manual.

O **EventFlow** resolve isso automatizando o ciclo de vida do ingresso:
criação do evento com capacidade definida, venda de ingressos com
precificação por categoria (padrão, early bird, VIP), cobrança junto a um
gateway de pagamento e check-in na entrada. O sistema serve a dois perfis
de usuário:

- **Organizador**: cria o evento, define capacidade e preço base.
- **Participante**: compra o ingresso e faz check-in na entrada.

## Escopo

**Entra:**

- Cadastro de eventos (nome, local, data, capacidade, preço base).
- Compra de ingresso com cálculo de preço por categoria e cobrança.
- Check-in de ingressos pagos.
- Notificação do participante após compra e após check-in.
- Resiliência na chamada ao gateway de pagamento (retry + circuit breaker).

**Fica de fora (não trivial, mas fora do prazo da atividade):**

- Autenticação/autorização completa de usuários (login, papéis, permissões).
- Integração real com um gateway de pagamento ou provedor de email/SMS —
  ambos são simulados (ver docs/7-transversal.md e
  `infrastructure/payment/mock_payment_gateway.py`).
- Reembolso e cancelamento de evento pelo organizador.
- Interface gráfica (o sistema expõe apenas uma API REST).

## Projeto Integrador

O EventFlow **não** reaproveita o Projeto Integrador do grupo: é um projeto
novo, criado especificamente para esta disciplina, para que toda a
arquitetura, SOLID, Clean Code e os padrões GoF aplicados aqui sejam
trabalho original do grupo para Padrões e Arquitetura de Software.
