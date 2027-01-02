---
name: unit-test-implementation
description: |
  Implement comprehensive unit tests with high coverage (80%+) using Pytest or Jest. Create fixtures,
  mock dependencies, write parameterized tests, and generate coverage reports. Use when writing unit
  tests, improving coverage, creating fixtures, mocking dependencies, or implementing TDD.
---

# Unit Test Implementation

Implement production-grade unit tests with high coverage, proper isolation, and maintainability.

## Workflow

### 1. Detect Existing Framework

Check for existing test infrastructure before implementing:
- **Python**: `pytest.ini`, `pyproject.toml`, `setup.cfg`, existing `test_*.py` files
- **JavaScript/TypeScript**: `jest.config.js`, `vitest.config.ts`, existing `*.test.js` files
- **Go**: existing `*_test.go` files
- If framework exists, follow its patterns. If none, recommend Pytest (Python) or Jest/Vitest (JS/TS).

### 2. Analyze Code Under Test

- Read the source code to understand functions, classes, and dependencies
- Identify pure functions (easy to test) vs functions with side effects (need mocking)
- Map external dependencies: APIs, databases, file I/O, environment variables
- Note edge cases: empty inputs, boundary values, null/None, error conditions

### 3. Create Test Structure

```
tests/
├── unit/
│   ├── conftest.py          # Shared fixtures (Pytest)
│   ├── test_models.py       # Model tests
│   ├── test_services.py     # Service layer tests
│   └── test_utils.py        # Utility function tests
```

### 4. Implement Tests Using AAA Pattern

Always follow **Arrange-Act-Assert**:

**Python (Pytest):**
```python
def test_create_user_success():
    # Arrange
    user_data = {"name": "John", "email": "john@example.com"}
    service = UserService()

    # Act
    result = service.create_user(user_data)

    # Assert
    assert result.id is not None
    assert result.name == "John"
```

**JavaScript (Jest):**
```javascript
describe('UserService', () => {
  it('should create user successfully', () => {
    // Arrange
    const userData = { name: 'John', email: 'john@example.com' };
    const service = new UserService();

    // Act
    const result = service.createUser(userData);

    // Assert
    expect(result.id).toBeDefined();
    expect(result.name).toBe('John');
  });
});
```

### 5. Create Fixtures

**Pytest fixtures:**
```python
import pytest

@pytest.fixture
def sample_user():
    return User(id=1, name="Test User", email="test@example.com")

@pytest.fixture
def db_session():
    session = create_test_session()
    yield session
    session.rollback()
    session.close()
```

**Jest setup:**
```javascript
let service;

beforeEach(() => {
  service = new UserService();
});

afterEach(() => {
  jest.restoreAllMocks();
});
```

### 6. Mock External Dependencies

**Pytest mocking:**
```python
from unittest.mock import patch, MagicMock

@patch('services.user_service.db')
def test_save_user(mock_db):
    mock_db.save.return_value = True
    result = save_user({"name": "Test"})
    assert result is True
    mock_db.save.assert_called_once()

@patch('services.user_service.requests.get')
def test_fetch_external_data(mock_get):
    mock_get.return_value = MagicMock(status_code=200, json=lambda: {"data": "value"})
    result = fetch_data("https://api.example.com")
    assert result == {"data": "value"}
```

**Jest mocking:**
```javascript
jest.mock('./database');

test('saves user to database', async () => {
  const mockSave = jest.fn().mockResolvedValue({ id: 1 });
  database.save = mockSave;

  const result = await saveUser({ name: 'Test' });

  expect(result.id).toBe(1);
  expect(mockSave).toHaveBeenCalledWith({ name: 'Test' });
});
```

### 7. Write Parameterized Tests

**Pytest:**
```python
@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("", ""),
    ("Hello World", "HELLO WORLD"),
    ("123", "123"),
])
def test_to_uppercase(input, expected):
    assert to_uppercase(input) == expected
```

**Jest:**
```javascript
test.each([
  ['hello', 'HELLO'],
  ['', ''],
  ['Hello World', 'HELLO WORLD'],
])('toUpperCase(%s) = %s', (input, expected) => {
  expect(toUpperCase(input)).toBe(expected);
});
```

### 8. Test Error Handling

```python
def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

def test_invalid_email():
    with pytest.raises(ValueError, match="Invalid email"):
        validate_email("not-an-email")
```

```javascript
test('throws on invalid input', () => {
  expect(() => divide(10, 0)).toThrow('Division by zero');
});

test('rejects invalid email', async () => {
  await expect(validateEmail('bad')).rejects.toThrow('Invalid email');
});
```

### 9. Test Async Code

**Pytest:**
```python
import pytest

@pytest.mark.asyncio
async def test_async_fetch():
    result = await fetch_user(user_id=1)
    assert result.name == "Test User"
```

**Jest:**
```javascript
test('fetches user asynchronously', async () => {
  const user = await fetchUser(1);
  expect(user.name).toBe('Test User');
});
```

### 10. Generate Coverage Reports

```bash
# Python
pytest --cov=src --cov-report=html --cov-report=term-missing

# JavaScript
jest --coverage --coverageReporters="text" --coverageReporters="html"
```

**Coverage targets:**
- Overall: >= 80% line coverage
- Critical paths: >= 90%
- New code: 100% of new functions tested

## Test Categories Checklist

For each function/method under test, cover:

| Category | What to Test | Example |
|:---------|:-------------|:--------|
| Happy path | Normal successful operation | Valid input returns expected output |
| Edge cases | Boundary values, empty inputs | Empty string, zero, max int, single-item list |
| Error handling | Invalid input, exceptions | None/null, wrong types, out of range |
| State changes | Side effects, mutations | Object state after method call |
| Return values | All possible return types | Different branches return different types |

## Quality Standards

- **Independence**: tests run in any order, no shared mutable state
- **Isolation**: each test cleans up after itself
- **Speed**: unit tests <1s each, full suite <2 minutes
- **Clarity**: test names describe behavior (`test_create_user_with_duplicate_email_raises_error`)
- **No real I/O**: mock all external dependencies (DB, API, filesystem)
- **Deterministic**: same result every run, no randomness without seeding

## Quality Checklist

- [ ] >= 80% code coverage (line coverage)
- [ ] All public functions have tests
- [ ] Happy path covered for each function
- [ ] Edge cases tested (empty, null, boundary)
- [ ] Error conditions tested (exceptions, invalid input)
- [ ] External dependencies mocked
- [ ] Tests are independent and isolated
- [ ] Test names clearly describe what they test
- [ ] No flaky tests (deterministic)
- [ ] Coverage report generated

For detailed mocking patterns, see [mocking_guide.md](references/mocking_guide.md).
For coverage best practices, see [coverage_best_practices.md](references/coverage_best_practices.md).
For advanced test patterns, see [test_patterns.md](references/test_patterns.md).
