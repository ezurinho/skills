---
name: flutter-architecture
description: Comprehensive guide for architecting Flutter applications following MVVM pattern and best practices with modular feature-first organization using modules/ directory. Use when working with Flutter projects to structure code properly, implement clean architecture layers (UI/ViewModels, Data/Repositories, Models), apply recommended design patterns, and organize projects using modular approach with data/, models/, ui/ structure for scalable, maintainable apps.
metadata:
  author: Stanislav [MADTeacher] Chernyshev
  version: "1.0"
---

# Flutter Architecture

## Overview

Provides architectural guidance and best practices for building scalable Flutter applications using MVVM pattern with **modular feature-first architecture**.

**DEFAULT APPROACH**: This project uses **modular feature-first architecture** by default, assuming the app can grow. Use layer-first only if the user explicitly requests it or confirms a small, simple app.

## Project Structure (Default: Modular Feature-First)

**This is the standard structure for this project:**

```
lib/
├── modules/              # Feature modules (business features)
│   ├── auth/
│   │   ├── data/
│   │   │   ├── repositories/
│   │   │   └── services/
│   │   ├── models/
│   │   └── ui/
│   │       ├── viewmodels/
│   │       └── views/
│   │           ├── pages/
│   │           └── components/
│   ├── profile/
│   │   ├── data/
│   │   │   ├── repositories/
│   │   │   └── services/
│   │   ├── models/
│   │   └── ui/
│   │       ├── viewmodels/
│   │       └── views/
│   │           ├── pages/
│   │           └── components/
│   └── appointments/
│       ├── data/
│       ├── models/
│       └── ui/
├── shared/               # Shared resources across modules
│   ├── core/            # Core utilities, constants, extensions
│   ├── data/            # Shared repositories, services
│   ├── models/          # Shared models
│   └── ui/              # Shared widgets, theme, styles
└── main.dart
```

### Module Structure Breakdown

Each module follows this structure:

```
module_name/
├── data/                 # Data layer
│   ├── repositories/     # Single source of truth, aggregates services
│   └── services/         # API clients, database access, platform APIs
├── models/               # Data models (domain entities)
└── ui/                   # Presentation layer
    ├── viewmodels/       # UI logic, state management (Riverpod)
    └── views/            # Widget layer
        ├── pages/        # Full-screen pages (routes)
        └── components/   # Reusable UI components for this module
```

**Key Points:**
- **Modular by default** - Assume app will grow and scale
- **Self-contained features** - Each module is independent
- **Clear separation** - data/, models/, ui/ layers
- **Pages vs Components** - Full screens vs reusable widgets
- **Shared resources** - Common code in shared/

### When to Use Layer-First (Alternative)

**Only if the user explicitly requests it**, organize by architectural layers instead of modules:

```
lib/
├── data/
│   ├── repositories/
│   ├── services/
│   └── models/
├── ui/
│   ├── viewmodels/
│   └── views/
└── shared/
```

**When to use:**
- User explicitly prefers it
- Very small apps (< 5 screens)
- Simple business logic with no feature isolation needed

**Note:** This project uses **modular structure by default**.

## Quick Start

Start with these core concepts:

1. **Separation of concerns** - Split app into UI and Data layers
2. **MVVM pattern** - Use Views, ViewModels, Repositories, and Services
3. **Single source of truth** - Repositories hold the authoritative data
4. **Unidirectional data flow** - State flows from data → logic → UI

For detailed concepts, see [Concepts](references/concepts.md).

## Architecture Layers

Flutter apps should be structured in layers:

- **UI Layer**: Views (widgets) and ViewModels (UI logic)
- **Data Layer**: Repositories (SSOT) and Services (data sources)
- **Domain Layer** (optional): Use-cases for complex business logic

See [Layers Guide](references/layers.md) for detailed layer responsibilities and interactions.

## Core Components

### Views (`modules/*/ui/views/`)
- **Pages**: Full-screen widgets representing routes (e.g., `login_page.dart`)
- **Components**: Reusable UI widgets for a specific module (e.g., `appointment_card.dart`)
- Contain minimal logic (animations, simple conditionals, routing)
- Receive data from ViewModels via Riverpod providers
- Pass events via ViewModel commands

### ViewModels (`modules/*/ui/viewmodels/`)
- Transform repository data into UI state
- Manage UI state with Riverpod (AsyncNotifier, StateNotifier)
- Handle business logic for UI interactions
- Sync with Hive cache when offline-first is needed
- Expose state reactively (AsyncValue<T>, StateProvider)

**Important**: When creating, editing, or working with ViewModels, always consult the **flutter-riverpod-expert skill** for best practices on Riverpod patterns, code generation, lifecycle management, and cache synchronization.

### Repositories (`modules/*/data/repositories/`)
- Single source of truth for data types
- Aggregate data from services
- Handle caching (Hive), error handling, retry logic
- Expose data as domain models

**Important**: When implementing repositories with Hive cache, always consult the **flutter-hive-cache skill** for patterns on cache synchronization, hash-based incremental sync, and offline-first architecture.

### Services (`modules/*/data/services/`)
- Wrap external data sources (APIs, Firestore, platform APIs)
- Stateless data access layer
- One service per data source (e.g., `auth_service.dart`, `api_service.dart`)

## Design Patterns

Common patterns for robust Flutter apps:

- **Command Pattern** - Encapsulate actions with Result handling
- **Result Type** - Type-safe error handling
- **Repository Pattern** - Abstraction over data sources
- **Offline-First** - Optimistic UI updates with sync

See [Design Patterns](references/design-patterns.md) for implementation details.

## When to Use This Skill

Use this skill when:
- Designing or refactoring Flutter app architecture
- Creating a new module in the `modules/` directory
- Structuring `data/`, `models/`, `ui/` layers within a module
- Implementing MVVM pattern with Riverpod ViewModels
- Deciding between `pages/` and `components/` in ui/views/
- Adding repositories, services, or viewmodels
- Applying best practices and design patterns

## Resources

### references/
- [concepts.md](references/concepts.md) - Core architectural principles (separation of concerns, SSOT, UDF)
- [feature-first.md](references/feature-first.md) - Feature-first project organization and best practices
- [mvvm.md](references/mvvm.md) - MVVM pattern implementation in Flutter
- [layers.md](references/layers.md) - Detailed layer responsibilities and interactions
- [design-patterns.md](references/design-patterns.md) - Common patterns and implementations

### assets/
- [command.dart](assets/command.dart) - Command pattern template for encapsulating actions
- [result.dart](assets/result.dart) - Result type for safe error handling
- [examples/](assets/examples/) - Code examples showing architecture in practice
