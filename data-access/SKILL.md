---
name: data-access
description: Data access patterns for Python backends. Use when implementing repositories, SQLAlchemy models, database connections, caching with Redis, or data persistence. Covers repository pattern and async database operations.
allowed-tools: Read, Grep, Glob, Bash
---

# Data Access Guide

## Purpose

Provides patterns for data persistence including the repository pattern, SQLAlchemy async implementations, database connections, and caching strategies.

## When This Skill Activates

- Implementing repository interfaces
- Creating SQLAlchemy models
- Setting up database connections
- Working with async database operations
- Implementing caching with Redis
- Database migrations and schema changes

## Core Principles

1. **Interface in application layer**: Repository interfaces belong with use cases
2. **Implementation in infrastructure**: Concrete repos are infrastructure
3. **Entity-Model mapping**: Keep domain entities clean, map to ORM models
4. **Unit of work**: Use session/transaction per request
5. **Cache appropriately**: Cache reads, invalidate on writes

## Resource Files

| Resource | Description |
|----------|-------------|
| [repository-pattern.md](resources/repository-pattern.md) | Repository interfaces and implementations |
| [caching.md](resources/caching.md) | Redis caching patterns and strategies |

## Quick Reference

### Repository Interface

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

### SQLAlchemy Implementation

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

class SQLAlchemyUserRepository(UserRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def save(self, user: User) -> None:
        model = self._to_model(user)
        await self._session.merge(model)
        await self._session.commit()
```

### Database Connection

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

engine = create_async_engine(
    "postgresql+asyncpg://user:pass@localhost/db",
    pool_size=10,
    max_overflow=20,
)

async_session_factory = async_sessionmaker(engine, class_=AsyncSession)

async def get_db_session():
    async with async_session_factory() as session:
        yield session
```

### Caching Pattern

```python
import redis.asyncio as redis

class CachedUserRepository(UserRepositoryInterface):
    def __init__(self, repository: UserRepositoryInterface, cache: redis.Redis):
        self._repository = repository
        self._cache = cache

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        cached = await self._cache.get(f"user:{user_id}")
        if cached:
            return User(**json.loads(cached))

        user = await self._repository.get_by_id(user_id)
        if user:
            await self._cache.set(f"user:{user_id}", json.dumps(asdict(user)), ex=3600)
        return user
```

## Best Practices

1. **Abstract data access**: Use interfaces for flexibility
2. **Map entities to models**: Keep domain clean
3. **Use async operations**: Non-blocking database calls
4. **Pool connections**: Configure appropriate pool sizes
5. **Cache strategically**: Not everything needs caching

## Related Skills

- `application-layer` - Interfaces defined here, used there
- `domain-modeling` - Entities that repositories persist
- `async-patterns` - Async database patterns
