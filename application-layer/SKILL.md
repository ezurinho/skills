---
name: application-layer
description: Application layer patterns for Python backends. Use when creating use cases, DTOs, repository interfaces, or application services. Covers orchestration logic without business rules.
allowed-tools: Read, Grep, Glob, Bash
---

# Application Layer Guide

## Purpose

Provides patterns for building the application layer - use cases that orchestrate domain objects, DTOs for data transfer, and interfaces for infrastructure abstraction.

## When This Skill Activates

- Creating use cases or application services
- Designing DTOs (Data Transfer Objects)
- Defining repository or service interfaces
- Implementing cross-cutting application concerns
- Orchestrating multiple domain objects

## Core Principles

1. **One use case, one class**: Keep use cases focused and single-purpose
2. **Input/Output DTOs**: Define explicit contracts with dataclasses
3. **Dependency injection**: Accept interfaces in constructors
4. **No framework imports**: Keep application layer portable
5. **Transaction boundaries**: Use cases define transaction scope

## Resource Files

| Resource | Description |
|----------|-------------|
| [application-layer.md](resources/application-layer.md) | Complete guide to use cases, DTOs, and interfaces |

## Quick Reference

### Use Case Pattern

```python
from dataclasses import dataclass
from uuid import UUID, uuid4

@dataclass
class CreateOrderInput:
    customer_id: UUID
    items: list[OrderItemInput]

@dataclass
class CreateOrderOutput:
    order_id: UUID
    total: str
    status: str

class CreateOrderUseCase:
    def __init__(
        self,
        order_repository: OrderRepositoryInterface,
        product_repository: ProductRepositoryInterface,
    ):
        self._order_repo = order_repository
        self._product_repo = product_repository

    async def execute(self, input_data: CreateOrderInput) -> CreateOrderOutput:
        order = Order(id=uuid4(), customer_id=input_data.customer_id)

        for item in input_data.items:
            product = await self._product_repo.get_by_id(item.product_id)
            if not product:
                raise EntityNotFoundError(f"Product {item.product_id} not found")
            order.add_item(OrderItem(...))

        await self._order_repo.save(order)
        return CreateOrderOutput(order_id=order.id, total=str(order.total), status=order.status)
```

### Interface Pattern

```python
from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID

class UserRepositoryInterface(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        pass

    @abstractmethod
    async def save(self, user: User) -> None:
        pass

    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        pass
```

### DTO Pattern

```python
from dataclasses import dataclass
from uuid import UUID

@dataclass
class UserDTO:
    id: UUID
    email: str
    name: str

    @classmethod
    def from_entity(cls, user: User) -> "UserDTO":
        return cls(id=user.id, email=user.email, name=user.name)
```

## Best Practices

1. **Thin use cases**: Orchestrate, don't implement business logic
2. **Explicit dependencies**: Inject all dependencies via constructor
3. **Async by default**: Use async/await for I/O operations
4. **No HTTP concerns**: Use cases don't know about HTTP
5. **Validate inputs**: Check preconditions before processing

## Related Skills

- `clean-architecture` - Layer organization and dependency rules
- `domain-modeling` - Entities that use cases orchestrate
- `data-access` - Repository implementations
- `api-development` - Routes that call use cases
