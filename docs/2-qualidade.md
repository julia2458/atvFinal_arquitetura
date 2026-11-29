# 2. Atributos de qualidade

Seguindo a ISO/IEC 25010:2023 (livro-texto, capítulo 2, seção 2.3), o grupo
escolheu três atributos de qualidade como prioridade para o EventFlow.

## 2.1 Confiabilidade (Reliability)

**Por que este e não outro:** o passo mais frágil do fluxo de compra é a
chamada a um serviço externo — o gateway de pagamento. Uma falha
transitória nesse serviço não pode derrubar a compra nem deixar o sistema
tentando indefinidamente.

**Decisão de arquitetura que atende:** [ADR-0005](../adrs/0005-resiliencia-gateway-pagamento.md)
— `ResilientPaymentGateway` aplica retry com backoff e um circuit breaker
em torno de qualquer `PaymentGateway`
(`src/eventflow/infrastructure/payment/resilient_payment_gateway.py`).

**Medida observável:** nos testes de resiliência
(`tests/test_resilient_payment_gateway.py`), uma falha transitória simulada
nas duas primeiras tentativas ainda resulta em compra concluída na
terceira — ou seja, falhas isoladas não derrubam a compra. Falhas
consecutivas acima do limite configurado (padrão: 3) abrem o circuito e
passam a falhar rápido, em vez de continuar sobrecarregando o gateway.

## 2.2 Manutenibilidade (Maintainability)

**Por que este e não outro:** o grupo precisa evoluir o sistema ao longo do
trabalho (novas categorias de ingresso, troca de banco, novo canal de
notificação) sem reescrever as regras de negócio a cada mudança de
infraestrutura.

**Decisão de arquitetura que atende:** [ADR-0003](../adrs/0003-organizacao-interna-hexagonal.md)
— arquitetura interna em portas e adaptadores: domínio e aplicação
dependem apenas de interfaces (`src/eventflow/domain/ports.py`), nunca de
implementações concretas.

**Medida observável:** a suíte de testes (43 testes, `pytest -q`) cobre
domínio, aplicação e infraestrutura isoladamente; `tests/test_repositories.py`
roda os mesmos cenários contra duas implementações diferentes de cada
repositório (SQLite e em memória) sem nenhuma alteração no teste,
evidenciando que trocar a implementação concreta não exige tocar em código
cliente.

## 2.3 Eficiência de desempenho (Performance Efficiency)

**Por que este e não outro:** a rota de compra de ingresso é o fluxo mais
acessado do sistema (é executada a cada venda) e não deve introduzir
latência perceptível para quem está comprando.

**Decisão de arquitetura que atende:** [ADR-0001](../adrs/0001-estilo-arquitetural-monolito-modular.md)
— monólito modular: todas as chamadas entre domínio, aplicação e
infraestrutura acontecem em processo (chamadas de função), sem salto de
rede entre módulos internos, ao custo de não poder escalar cada módulo de
forma independente (ver "Custo real" do estilo escolhido em
docs/3-arquitetura.md).

**Medida observável (alvo):** tempo de resposta p95 abaixo de 300 ms para
`POST /events/{id}/tickets` em ambiente local, sem latência de rede real
(o gateway de pagamento é simulado em processo).

## 2.4 Trade-off assumido

O grupo **piorou de propósito a simplicidade imediata do código** para
ganhar manutenibilidade e confiabilidade: em vez de os casos de uso
chamarem SQLAlchemy e um gateway de pagamento diretamente, existe uma
camada de portas (`domain/ports.py`) e uma raiz de composição
(`interface/api/dependencies.py`) que injeta as implementações concretas.
Isso significa mais arquivos, mais um nível de indireção para seguir o
fluxo na primeira leitura, e mais código para alguém novo no projeto
entender antes de fazer a primeira mudança. O grupo considerou esse custo
aceitável porque o trabalho exige demonstrar DIP e trocar implementações
(SQLite ↔ em memória) sem alterar casos de uso — algo inviável com
acoplamento direto a frameworks.
