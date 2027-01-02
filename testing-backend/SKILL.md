---
name: testing-backend
description: Testing patterns for Python backends with pytest. Use when writing unit tests, integration tests, API tests, or setting up test fixtures. Covers pytest-asyncio, mocking, and test containers.
allowed-tools: Read, Grep, Glob, Bash
---

# Testing Guide

## Purpose

Provides patterns for testing Python backend applications including unit tests, integration tests, API tests, fixtures, and factories.

## When This Skill Activates

- Writing unit tests for domain logic
- Creating integration tests with databases
- Testing API endpoints
- Setting up pytest fixtures
- Mocking dependencies
- Using test containers

## Core Principles

1. **Test behavior, not implementation**: Focus on what, not how
2. **One assertion per test**: Keep tests focused
3. **Descriptive names**: `test_cannot_confirm_empty_order`
4. **Use factories**: Don't repeat entity creation
5. **Isolate tests**: Each test should be independent

## Resource Files

| Resource | Description |
|----------|-------------|
| [testing-guide.md](resources/testing-guide.md) | Complete testing strategies and examples |

## Quick Reference

### Unit Test Pattern

```python
import pytest
from uuid import uuid4

class TestOrder:
    def test_add_item(self):
        order = Order(id=uuid4(), customer_id=uuid4())
        item = OrderItem(product_id=uuid4(), quantity=2, unit_price=Money(Decimal("10")))

        order.add_item(item)

        assert len(order.items) == 1
        assert order.total == Money(Decimal("20"))

    def test_cannot_confirm_empty_order(self):
        order = Order(id=uuid4(), customer_id=uuid4())

        with pytest.raises(OrderValidationError, match="empty"):
            order.confirm()
```

### Use Case Test with Mocks

```python
class TestCreateUserUseCase:
    @pytest.fixture
    def mock_user_repository(self):
        repo = AsyncMock()
        repo.exists_by_email.return_value = False
        return repo

    @pytest.fixture
    def use_case(self, mock_user_repository):
        return CreateUserUseCase(user_repository=mock_user_repository)

    async def test_create_user_success(self, use_case, mock_user_repository):
        input_data = CreateUserInput(email="test@example.com", name="Test")

        result = await use_case.execute(input_data)

        assert result.email == "test@example.com"
        mock_user_repository.save.assert_called_once()
```

### Integration Test with TestContainers

```python
import pytest
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer("postgres:15") as postgres:
        yield postgres

@pytest.fixture
async def db_session(postgres_container):
    url = postgres_container.get_connection_url()
    engine = create_async_engine(url.replace("postgresql://", "postgresql+asyncpg://"))
    async with async_sessionmaker(engine)() as session:
        yield session
        await session.rollback()
```

### API Test Pattern

```python
from httpx import AsyncClient, ASGITransport

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c

class TestUsersAPI:
    async def test_create_user(self, client):
        response = await client.post("/api/v1/users/", json={"email": "test@example.com", "name": "Test"})

        assert response.status_code == 201
        assert response.json()["email"] == "test@example.com"
```

## Best Practices

1. **Fast unit tests**: Mock external dependencies
2. **Realistic integration tests**: Use test containers
3. **Isolate API tests**: Override dependencies
4. **Use factories**: Consistent test data creation
5. **Async testing**: Use pytest-asyncio

## Related Skills

- `domain-modeling` - Domain logic to unit test
- `application-layer` - Use cases to test with mocks
- `api-development` - API endpoints to test
