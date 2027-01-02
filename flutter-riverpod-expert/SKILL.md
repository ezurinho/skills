---
name: flutter-riverpod-expert
description: Expert knowledge in Flutter Riverpod state management (2025 best practices). Use when working with Riverpod, Flutter state management, AsyncNotifier, provider types, code generation with riverpod_generator, state synchronization, or when the user mentions data fetching, mutations, reactive state, performance optimization, or testing in Flutter apps. Covers AsyncNotifierProvider patterns, repository architecture, autoDispose, family providers, and common anti-patterns to avoid.
---

# Flutter Riverpod Expert - 2025 Best Practices

Expert in Flutter Riverpod state management following 2025 best practices and project-specific ViewModel architecture.

> **Note on Structure**: This skill uses `features/` as a generic term for feature modules and includes examples with `shared/` directory for common code. Adapt the structure to your specific project organization (e.g., `modules/` instead of `features/`).

## When to Use This Skill

Activate when the user mentions:
- Riverpod, providers, state management, ViewModels
- AsyncNotifier, code generation, build_runner
- Data fetching, mutations, reactive state, cache synchronization
- Performance issues, rebuilds, optimization
- Testing, dependency injection, repository patterns
- Hive cache, autoDispose, memory management

## Core Principles (2025)

1. **Code Generation** - Always use `@riverpod` annotations with `riverpod_generator`
2. **ViewModel Architecture** - AsyncNotifier + Hive cache + lifecycle management
3. **Separation of Concerns** - ViewModel → Filter → Derived → UI
4. **AutoDispose by Default** - Automatic with codegen
5. **Performance First** - Use `select()` to optimize rebuilds
6. **Cache-First** - Return cached data immediately, load in background


## Provider Selection Guide

| Use Case | Provider Type | When to Use |
|----------|---------------|-------------|
| Immutable/Computed | `Provider` | Constants, computed values, transformations |
| Simple sync state | `NotifierProvider` | Counters, toggles, simple state |
| **Async with cache (PROJECT)** | `AsyncNotifierProvider` | **Lists with Hive cache, ViewModels** |
| Real-time streams | `StreamProvider` | Firebase, WebSocket streams |
| UI state |  `NotifierProvider` | Filters, pagination, sort order |
| Computed values | `Provider` | Derived/filtered lists |
| Parameterized | Family Provider | Single item by ID |

### Quick Examples

**ViewModel (Preferred in this project)**:
```dart
@riverpod
class AppointmentViewModel extends _$AppointmentViewModel {
  late final Box<Appointment> _hiveBox;
  late final AppointmentRepository _repository;

  @override
  AsyncValue<List<Appointment>> build() {
    _initialize();
    _load();
    return AsyncValue.data(_repository.getCachedAppointments());
  }

  Future<void> refresh() async {
    await _repository.loadAppointments();
  }
}
```

**Filter Provider**:
```dart
@riverpod
class AppointmentFilter extends _$AppointmentFilter {
  @override
  FilterOption build() => FilterOption.pending;

  void changeFilter(FilterOption newFilter) => state = newFilter;
}
```

**Derived Provider**:
```dart
@riverpod
List<Appointment> filteredAppointments(Ref ref) {
  final appointments = ref.watch(appointmentViewModelProvider).asData?.value ?? [];
  final filter = ref.watch(appointmentFilterProvider);
  return appointments.where((a) => a.matches(filter)).toList();
}
```

## Code Generation Setup

### Dependencies
```yaml
dependencies:
  flutter_riverpod: ^2.5.0
  riverpod_annotation: ^2.3.0

dev_dependencies:
  build_runner: ^2.4.0
  riverpod_generator: ^2.4.0
  riverpod_lint: ^2.3.0
```

### Run Generator

**Watch mode** (RECOMMENDED during development - auto-regenerates on save):
```bash
dart run build_runner watch -d
```

**One-time build** (after editing providers):
```bash
dart run build_runner build --delete-conflicting-outputs
```

Or with Flutter:
```bash
flutter pub run build_runner build --delete-conflicting-outputs
```

## Reference Guide

Load detailed guidance based on what the user needs:

| Topic | Reference File | Load When |
|-------|----------------|-----------|
| **ViewModel Architecture** | [viewmodel-complete.md](references/viewmodel-complete.md) | Creating ViewModels, lifecycle, cache sync, complete examples |
| **Repository + Cache** | [repository-cache.md](references/repository-cache.md) | Repository pattern, Hive integration, cache strategies, DI |
| **Performance** | [performance.md](references/performance.md) | Optimizing rebuilds, ref.watch vs select vs read, derived providers |
| **Family & AutoDispose** | [family-autodispose.md](references/family-autodispose.md) | Parameterized providers, memory management, keepAlive |
| **Error Handling** | [error-handling.md](references/error-handling.md) | AsyncValue.guard, UI error handling, recovery patterns |
| **Testing** | [testing.md](references/testing.md) | Provider tests, widget tests, mocking, integration tests |
| **Anti-Patterns** | [anti-patterns.md](references/anti-patterns.md) | Common mistakes, what to avoid, performance pitfalls |

## Project Architecture

### 5-Layer Structure

```
Repository → ViewModel → Filter/Derived → UI
   ↓            ↓            ↓
  Hive      AsyncValue    Computed
  Cache     + Lifecycle   Values
```

1. **Repository** - API + Hive cache
2. **ViewModel** - AsyncNotifier + lifecycle + sync
3. **Filter** - UI state (filter, sort, pagination)
4. **Derived** - Computed values (filtered lists)
5. **UI** - ConsumerWidget with .when()

### File Organization

```
lib/
├── features/
│   └── feature_name/
│       ├── data/
│       │   └── repository.dart          # Repository with Hive
│       ├── models/
│       │   └── entity.dart              # Data models
│       ├── viewmodels/
│       │   ├── entity_viewmodel.dart    # ViewModel + Filter + Derived
│       │   └── entity_viewmodel.g.dart  # Generated
│       └── screens/
│           └── entity_screen.dart        # UI
└── shared/
    ├── data/                             # Shared repositories, services
    ├── models/                           # Shared models
    └── ui/                               # Shared widgets
```

### Naming Conventions

- **ViewModels**: `{Entity}ViewModel` (e.g., `AppointmentViewModel`)
- **Filters**: `{Entity}Filter` (e.g., `AppointmentFilter`)  
- **Derived**: `filtered{Entities}`, `{entity}ById`
- **Repositories**: `{Entity}Repository`

**Organization Notes**:
- Feature-specific ViewModels and Repositories go in `features/{feature_name}/`
- Shared services (Auth, API client) go in `shared/data/services/`
- Shared models (User) go in `shared/models/`
- This allows features to be self-contained while sharing common infrastructure

## Quick Decision Guide

**When the user asks about...**

- **"How to create a ViewModel?"** → Load [viewmodel-complete.md](references/viewmodel-complete.md)
- **"Performance is bad"** → Load [performance.md](references/performance.md)
- **"How to setup repository?"** → Load [repository-cache.md](references/repository-cache.md)
- **"Provider with parameter?"** → Load [family-autodispose.md](references/family-autodispose.md)
- **"How to handle errors?"** → Load [error-handling.md](references/error-handling.md)
- **"How to test providers?"** → Load [testing.md](references/testing.md)
- **"Is this code bad?"** → Load [anti-patterns.md](references/anti-patterns.md)

## Instructions for Use

When working with Riverpod in this project:

1. **Always use code generation** with `@riverpod`
2. **Follow ViewModel pattern** (see viewmodel-complete.md)
3. **Separate UI state** into Filter providers
4. **Create derived providers** for computed values
5. **Optimize with** `ref.select()` (see performance.md)
6. **Return cached data first** for optimistic UI
7. **Setup Hive listeners** for cache sync
8. **Clean up** with `ref.onDispose()`
9. **Handle errors** with AsyncValue.guard() (see error-handling.md)
10. **Test thoroughly** (see testing.md)

## Common Patterns Checklist

Quick checks for common scenarios:

✅ **ViewModel**: Late final dependencies → build() returns cached → _load() syncs → onDispose cleanup  
✅ **Performance**: Use select() for properties → Extract items to widgets → Create derived providers  
✅ **Errors**: Wrap with AsyncValue.guard() → Handle with .when() → Listen for side effects  
✅ **Testing**: Override with mocks → Test all states → Dispose containers

## Integration with Other Skills

This skill works best combined with:

- **flutter-hive-cache** - For complete Hive cache implementation patterns, TypeAdapter generation, HiveService setup, sync strategies, and offline-first architecture
- **flutter-architecture** - For overall project structure, module organization, and architectural decisions

When implementing ViewModels with Hive cache, consult both **flutter-riverpod-expert** (this skill) and **flutter-hive-cache** for complete patterns.
