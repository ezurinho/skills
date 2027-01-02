---
name: e2e-test-implementation
description: Build end-to-end test scenarios using Playwright with Page Object Model pattern for complete user workflow testing. Use when implementing E2E tests, browser automation, user flow testing, UI testing, or testing critical paths from the user's perspective.
---

# E2E Test Implementation

Create robust, maintainable end-to-end tests using Playwright to verify complete user workflows from the browser perspective.

## Workflow

### 1. Identify Critical User Flows

Prioritize the most important user journeys:
- Authentication (signup, login, logout)
- Core CRUD actions (create, edit, delete)
- Purchase/checkout flows
- Search and filtering
- Profile management

### 2. Set Up Playwright

```bash
npm init playwright@latest
```

**Configuration (playwright.config.ts):**
```typescript
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 30000,
  expect: { timeout: 5000 },
  fullyParallel: true,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [['html'], ['json', { outputFile: 'test-results/results.json' }]],
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
  ],
});
```

### 3. Create Page Object Model

**Structure:**
```
tests/
├── e2e/
│   ├── auth.spec.ts
│   ├── dashboard.spec.ts
│   └── checkout.spec.ts
├── pages/
│   ├── LoginPage.ts
│   ├── DashboardPage.ts
│   └── CheckoutPage.ts
├── components/
│   ├── NavBar.ts
│   └── Modal.ts
└── fixtures/
    ├── auth.ts
    └── test-data.ts
```

**Page Object:**
```typescript
import { Page, Locator } from '@playwright/test';

export class LoginPage {
  readonly page: Page;
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly loginButton: Locator;
  readonly errorMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.usernameInput = page.locator('[data-testid="username"]');
    this.passwordInput = page.locator('[data-testid="password"]');
    this.loginButton = page.locator('[data-testid="login-button"]');
    this.errorMessage = page.locator('[data-testid="error-message"]');
  }

  async goto() { await this.page.goto('/login'); }

  async login(username: string, password: string) {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
    await this.loginButton.click();
    await this.page.waitForURL('/dashboard');
  }
}
```

### 4. Write Test Scenarios

```typescript
import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';

test.describe('Authentication', () => {
  test('successful login redirects to dashboard', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.login('testuser', 'password123');
    await expect(page).toHaveURL('/dashboard');
  });

  test('invalid credentials show error', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.login('testuser', 'wrong');
    await expect(loginPage.errorMessage).toContainText('Invalid credentials');
  });
});

test.describe('Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.login('testuser', 'password123');
  });

  test('create new item', async ({ page }) => {
    await page.click('[data-testid="create-button"]');
    await page.fill('[data-testid="title"]', 'New Item');
    await page.click('[data-testid="submit"]');
    await expect(page.locator('[data-testid="item-list"]')).toContainText('New Item');
  });
});
```

### 5. Custom Fixtures

```typescript
import { test as base } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';

export const test = base.extend({
  authenticatedPage: async ({ page }, use) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.login('testuser', 'password123');
    await use(page);
  }
});
```

### 6. Waiting Strategies

```typescript
// Wait for element state
await page.locator('[data-testid="button"]').waitFor({ state: 'visible' });
await page.locator('[data-testid="loading"]').waitFor({ state: 'hidden' });

// Wait for navigation
await page.waitForURL('/dashboard');

// Wait for API response
await Promise.all([
  page.waitForResponse(r => r.url().includes('/api/users') && r.status() === 200),
  page.click('[data-testid="load-users"]')
]);

// Wait for custom condition
await page.waitForFunction(() => document.querySelectorAll('.item').length === 5);
```

### 7. Network Mocking

```typescript
test('handles network errors gracefully', async ({ page }) => {
  await page.route('**/api/users', route => route.abort());
  await page.goto('/users');
  await expect(page.locator('[data-testid="error-message"]')).toContainText('Failed to load');
});
```

## Locator Priority (Best to Worst)

| Priority | Method | Example |
|:---------|:-------|:--------|
| 1 | data-testid | `page.locator('[data-testid="submit"]')` |
| 2 | Role | `page.getByRole('button', { name: 'Submit' })` |
| 3 | Label | `page.getByLabel('Email')` |
| 4 | Text | `page.getByText('Welcome')` |
| 5 | CSS (avoid) | `page.locator('.submit-btn')` |

## Best Practices

- **Page Object Model**: Keep selectors in page objects, test logic in specs
- **data-testid attributes**: Stable across UI changes, clear meaning
- **Independent tests**: Runnable in isolation, no order dependency
- **Proper waits**: Use auto-waiting and explicit waits, avoid `waitForTimeout`
- **Failure artifacts**: Capture screenshots, videos, and traces on failure
- **Parallel execution**: Configure `fullyParallel: true` for speed

## Quality Checklist

- [ ] All critical user paths covered (top 5-10 workflows)
- [ ] Page Object Model implemented (no selectors in test files)
- [ ] Proper async waits (no arbitrary sleeps)
- [ ] Tests independent (run in any order)
- [ ] Authentication flows tested
- [ ] Form validation tested
- [ ] Error scenarios tested
- [ ] Screenshots/videos configured for failures
- [ ] CI/CD integration configured
- [ ] Full suite runs in <5 minutes
