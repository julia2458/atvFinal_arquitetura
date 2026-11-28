# Diagrama de classes — Strategy (precificação)

```mermaid
classDiagram
    class PricingStrategy {
        <<interface>>
        +calculate_price(event, reference) Money
    }
    class StandardPricingStrategy {
        +calculate_price(event, reference) Money
    }
    class EarlyBirdPricingStrategy {
        -discount_percent: float
        -days_before: int
        +calculate_price(event, reference) Money
    }
    class VipPricingStrategy {
        -surcharge_percent: float
        +calculate_price(event, reference) Money
    }
    class PurchaseTicketUseCase {
        +execute(data) Ticket
    }

    PricingStrategy <|.. StandardPricingStrategy
    PricingStrategy <|.. EarlyBirdPricingStrategy
    PricingStrategy <|.. VipPricingStrategy
    PurchaseTicketUseCase ..> PricingStrategy : usa (resolve_pricing_strategy)
```
