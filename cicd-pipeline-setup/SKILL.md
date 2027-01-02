---
name: cicd-pipeline-setup
description: Create production-grade CI/CD pipelines with automated testing, multi-stage builds, and environment-specific deployments. Supports GitHub Actions, GitLab CI, Jenkins, and CircleCI. Use when setting up build pipelines, configuring automated deployments, implementing continuous integration or deployment, or adding release automation.
---

# CI/CD Pipeline Setup

Set up production-grade CI/CD pipelines that automate building, testing, and deploying applications.

## Workflow

### 1. Analyze Repository Structure

- Identify project type (Node.js, Python, Go, Java, etc.)
- Locate build configs (`package.json`, `requirements.txt`, `pom.xml`, `go.mod`)
- Check for existing CI/CD configs (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`)
- Identify test frameworks and deployment targets

### 2. Select CI/CD Platform

| Platform | Best When |
|:---------|:----------|
| **GitHub Actions** | GitHub-hosted repo, need PR integration, YAML preferred |
| **GitLab CI** | GitLab-hosted, need built-in container registry, Auto DevOps |
| **Jenkins** | Self-hosted required, complex orchestration, plugin ecosystem |
| **CircleCI** | Fast builds with Docker layer caching, SSH debugging |

### 3. Design Pipeline Stages

```
Install → Lint → Test → Build → Deploy → Verify → Notify
```

| Stage | Purpose | Example |
|:------|:--------|:--------|
| Install | Dependencies | `npm ci`, `pip install`, `go mod download` |
| Lint | Code quality | ESLint, Pylint, golangci-lint |
| Test | Unit + integration tests, coverage | `pytest --cov`, `npm test -- --coverage` |
| Build | Compile, Docker images, artifacts | `docker build`, `npm run build` |
| Deploy | Push to target environment | kubectl, AWS CLI, Vercel CLI |
| Verify | Health checks, smoke tests | `curl -f https://app.com/health` |
| Notify | Deployment status | Slack webhook, email |

### 4. Configure Environments

- **Development**: Auto-deploy on push to `develop`
- **Staging**: Auto-deploy on push to `main`
- **Production**: Manual approval or deploy on tag (`v*`)

Secrets go in the CI/CD platform's secret store. Never commit secrets to the repository.

### 5. Implement Caching

| Runtime | Cache | Key |
|:--------|:------|:----|
| Node.js | `node_modules/` | `package-lock.json` hash |
| Python | pip cache | `requirements.txt` hash |
| Go | Go modules | `go.sum` hash |
| Docker | Layer cache | Multi-stage builds + BuildKit |

### 6. Configure Quality Gates

- All tests pass (unit, integration, E2E)
- Coverage meets threshold (e.g., >= 80%)
- No critical security vulnerabilities
- Linter passes with no errors
- Manual approval required for production

### 7. Implement Rollback Strategy

**Automated triggers:** health check failures, error rate > 5%, response time > 2x baseline

**Manual:** provide rollback command, redeploy previous version, document procedure in runbook

## GitHub Actions Template

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [develop, main]
    tags: ['v*']
  pull_request:
    branches: [develop, main]

env:
  NODE_VERSION: '20'
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: 'npm'
      - run: npm ci
      - run: npm run lint

  test:
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: 'npm'
      - run: npm ci
      - run: npm test -- --coverage
      - uses: codecov/codecov-action@v4

  build:
    runs-on: ubuntu-latest
    needs: test
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/metadata-action@v5
        id: meta
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=ref,event=branch
            type=semver,pattern={{version}}
            type=sha
      - uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  deploy-staging:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    needs: build
    environment:
      name: staging
      url: https://staging.example.com
    steps:
      - name: Deploy to staging
        run: echo "Add deployment commands here"

  deploy-production:
    if: startsWith(github.ref, 'refs/tags/v')
    runs-on: ubuntu-latest
    needs: build
    environment:
      name: production
      url: https://example.com
    steps:
      - name: Deploy to production
        run: echo "Add deployment commands here"
      - name: Notify Slack
        uses: slackapi/slack-github-action@v2
        with:
          webhook-url: ${{ secrets.SLACK_WEBHOOK }}
          payload: |
            {"text": "Production deployed: ${{ github.ref_name }}"}
```

## GitLab CI Template

```yaml
stages: [install, lint, test, build, deploy]

variables:
  NODE_VERSION: "20"

cache:
  key:
    files: [package-lock.json]
  paths: [node_modules/, .npm/]

install:
  stage: install
  image: node:${NODE_VERSION}
  script: npm ci --cache .npm --prefer-offline
  artifacts:
    paths: [node_modules/]
    expire_in: 1 hour

lint:
  stage: lint
  image: node:${NODE_VERSION}
  dependencies: [install]
  script: npm run lint

test:
  stage: test
  image: node:${NODE_VERSION}
  dependencies: [install]
  script: npm test -- --coverage
  coverage: '/Statements\s*:\s*([^%]+)/'

build:
  stage: build
  image: docker:latest
  services: [docker:dind]
  script:
    - docker login -u $CI_REGISTRY_USER -p $CI_REGISTRY_PASSWORD $CI_REGISTRY
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
  only: [main, tags]

deploy:staging:
  stage: deploy
  script: echo "Deploy to staging"
  environment:
    name: staging
  only: [main]

deploy:production:
  stage: deploy
  script: echo "Deploy to production"
  environment:
    name: production
  when: manual
  only: [tags]
```

## Jenkins Pipeline Template

```groovy
pipeline {
    agent any
    environment {
        REGISTRY = 'registry.example.com'
        IMAGE_NAME = 'myapp'
    }
    stages {
        stage('Install') { steps { sh 'npm ci' } }
        stage('Lint') { steps { sh 'npm run lint' } }
        stage('Test') {
            steps { sh 'npm test -- --coverage' }
            post { always { junit 'test-results/**/*.xml' } }
        }
        stage('Build') {
            when { anyOf { branch 'main'; tag pattern: 'v\\d+\\.\\d+\\.\\d+' } }
            steps {
                script {
                    def tag = env.BRANCH_NAME == 'main' ? 'latest' : env.TAG_NAME
                    sh "docker build -t ${REGISTRY}/${IMAGE_NAME}:${tag} ."
                    sh "docker push ${REGISTRY}/${IMAGE_NAME}:${tag}"
                }
            }
        }
        stage('Deploy Staging') {
            when { branch 'main' }
            steps { sh 'echo "Deploy to staging"' }
        }
        stage('Deploy Production') {
            when { tag pattern: 'v\\d+\\.\\d+\\.\\d+' }
            steps {
                input message: 'Deploy to production?', ok: 'Deploy'
                sh 'echo "Deploy to production"'
            }
        }
    }
    post {
        failure { slackSend color: 'danger', message: "Failed: ${env.JOB_NAME} #${env.BUILD_NUMBER}" }
    }
}
```

## Common Patterns

### Monorepo Change Detection
```yaml
# GitHub Actions: only build services that changed
- uses: dorny/paths-filter@v3
  id: changes
  with:
    filters: |
      service-a:
        - 'services/service-a/**'
      service-b:
        - 'services/service-b/**'
```

### Database Migrations Before Deploy
```yaml
- name: Run migrations
  run: npm run migrate
- name: Deploy
  run: kubectl rollout restart deployment/myapp
- name: Verify
  run: kubectl rollout status deployment/myapp --timeout=5m && curl -f https://app.com/health
```

### Canary Deployment
```yaml
- name: Deploy canary (10%)
  run: kubectl apply -f k8s/canary-10.yaml
- name: Monitor error rate
  run: sleep 300 && check_error_rate.sh
- name: Full rollout
  run: kubectl apply -f k8s/deployment.yaml
```

## Quality Checklist

- [ ] All stages defined (install, lint, test, build, deploy)
- [ ] Dependency caching configured
- [ ] Test reports and coverage uploaded
- [ ] Docker images tagged with commit SHA and version
- [ ] Environment-specific deployments (dev, staging, prod)
- [ ] Secrets stored in platform secret store
- [ ] Quality gates enforced (tests pass, coverage threshold)
- [ ] Manual approval for production
- [ ] Notifications configured
- [ ] Rollback procedure documented
