---
name: flutter-hive-cache
description: Expert knowledge in Flutter Hive local database for offline-first architecture. Use when working with Hive cache, local storage, offline data, TypeAdapters, code generation, cache synchronization with remote APIs, repository patterns, or when the user mentions persistent storage, cache-first architecture, optimistic UI, data sync, or hybrid online/offline functionality.
---

# Flutter Hive Cache Expert

Expert in Flutter Hive for offline-first architecture with API synchronization following 2025 best practices.

> **Note on Structure**: This skill uses `features/` as a generic term for feature modules. Adapt to your project structure (e.g., `modules/`).

## When to Use This Skill

Activate when the user mentions:
- Hive, local database, cache, persistent storage
- Offline-first, optimistic UI, cache synchronization
- TypeAdapters, build_runner, code generation for Hive
- Repository pattern with cache layer
- Data sync, hash versioning, incremental updates
- Box management, HiveService, cache strategies

## Core Principles

1. **Cache-First** - Always return cached data immediately for instant UI
2. **Background Sync** - Load from API in background, update cache
3. **Reactive Updates** - Use `box.watch()` to listen for cache changes
4. **Unique IDs** - Combine multiple IDs for composite keys (e.g., `"${clinicId}_${appointmentId}"`)
5. **Code Generation** - Use `@HiveType` and `@HiveField` for type-safe adapters
6. **Hash Versioning** - Track data versions to only sync changed items
7. **Generic Service** - Centralize Hive operations in reusable service

## Quick Architecture Overview

```
Remote API → Repository → Hive Cache → ViewModel → UI
                ↓            ↓           ↓
           Mutations    box.watch()  AsyncValue
                         (reactive)
```

**Flow:**
1. UI requests data → ViewModel returns cached data immediately
2. Repository loads from API in background
3. API response updates Hive cache
4. Cache change triggers `box.watch()` listener
5. ViewModel syncs state from cache
6. UI rebuilds with fresh data

## Project Setup

### Dependencies

```yaml
dependencies:
  hive: ^2.2.3
  hive_flutter: ^1.1.0

dev_dependencies:
  build_runner: ^2.4.0
  hive_generator: ^2.0.0
```

### Initialize Hive

```dart
// main.dart
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await HiveService.init();
  runApp(MyApp());
}
```

## HiveService Pattern (Generic Cache Service)

Create a generic service to centralize Hive operations:

```dart
enum BoxType {
  userBox,
  appointmentBox,
  productBox,
  // Add more as needed
}

class HiveService<T> {
  final BoxType boxType;
  HiveService(this.boxType);

  String get boxName => boxType.name;

  static Future<void> init() async {
    await Hive.initFlutter();
    _registerAdapters();
    await _openBoxes();
  }

  static void _registerAdapters() {
    Hive
      ..registerAdapter(UserAdapter())
      ..registerAdapter(AppointmentAdapter())
      ..registerAdapter(ProductAdapter());
  }

  static Future<void> _openBoxes() async {
    await Future.wait([
      Hive.openBox<User>(BoxType.userBox.name),
      Hive.openBox<Appointment>(BoxType.appointmentBox.name),
      Hive.openBox<Product>(BoxType.productBox.name),
    ]);
  }

  // Generic CRUD operations
  Future<void> addItem(String key, T value) async {
    final box = Hive.box<T>(boxName);
    await box.put(key, value);
  }

  Future<T?> getItem(String key) async {
    final box = Hive.box<T>(boxName);
    return box.get(key);
  }

  List<T> getAllItems() {
    final box = Hive.box<T>(boxName);
    return box.values.toList();
  }

  Future<void> deleteItem(String key) async {
    final box = Hive.box<T>(boxName);
    await box.delete(key);
  }

  Future<void> deleteAll() async {
    final box = Hive.box<T>(boxName);
    await box.clear();
  }
}
```

## TypeAdapter Generation

### 1. Annotate Your Models

```dart
import 'package:hive/hive.dart';

part 'appointment.g.dart';

@HiveType(typeId: 0)
class Appointment {
  @HiveField(0)
  final int? id;

  @HiveField(1)
  final String? title;

  @HiveField(2)
  final DateTime? dateTimeStart;

  @HiveField(3)
  final String? hash;  // For versioning

  Appointment({this.id, this.title, this.dateTimeStart, this.hash});
}
```

**Important TypeId Rules:**
- Each `@HiveType` needs a unique `typeId` (0-223 user range)
- Each `@HiveField` needs a unique index within its class
- Never change field indices after deployment (breaks existing data)
- Keep a registry of typeIds to avoid conflicts

### 2. Generate Adapters

```bash
# Watch mode (recommended during development)
dart run build_runner watch -d

# One-time build
dart run build_runner build --delete-conflicting-outputs
```

### 3. Register Adapters

Register in `HiveService._registerAdapters()` before opening boxes.

## Repository Pattern with Hive Cache

### Complete Repository Example

```dart
@riverpod
AppointmentRepository appointmentRepository(Ref ref) {
  return AppointmentRepository();
}

class AppointmentRepository {
  final remote = AppointmentRemoteApi();
  final local = HiveService<Appointment>(BoxType.appointmentBox);

  // ============================================
  // CACHE OPERATIONS (Synchronous)
  // ============================================

  /// Get all cached items (instant)
  List<Appointment> getCachedAppointments() {
    final appointments = local.getAllItems();
    appointments.sort((a, b) => 
      a.dateTimeStart?.compareTo(b.dateTimeStart ?? DateTime.now()) ?? 0
    );
    return appointments;
  }

  /// Get single cached item by composite ID
  Future<Appointment?> getCachedAppointment(int appointmentId, int clinicId) async {
    final uniqueId = "${clinicId}_$appointmentId";
    return await local.getItem(uniqueId);
  }

  /// Cache single item
  Future<void> cacheAppointment(String id, Appointment item) async {
    await local.addItem(id, item);
  }

  // ============================================
  // API + CACHE SYNC (Asynchronous)
  // ============================================

  /// Load all appointments with hash-based incremental sync
  Future<bool> loadAppointments() async {
    final response = await remote.fetchAppointmentsIds();

    if (response != null) {
      for (var item in response) {
        for (var data in item['appointments_ids']) {
          final cached = await getCachedAppointment(data['id'], item['clinic_id']);
          final hasChanged = data['hash'] != cached?.hash;
          final isMissing = cached == null;
          
          if (hasChanged || isMissing) {
            loadAppointment(data['id'], item['clinic_id']);
          }
        }
      }
      return true;
    }
    return false;
  }

  /// Load single appointment and cache
  Future<bool> loadAppointment(int appointmentId, int clinicId) async {
    final response = await remote.fetchAppointment(appointmentId, clinicId);

    if (response != null) {
      final uniqueId = "${clinicId}_$appointmentId";
      final appointment = Appointment.fromJson(response);
      await cacheAppointment(uniqueId, appointment);
      return true;
    }
    return false;
  }

  // ============================================
  // MUTATIONS
  // ============================================

  Future<bool> createAppointment(Appointment appointment) async {
    final response = await remote.createAppointment(appointment);

    if (response != null) {
      final uniqueId = "${response['clinic_id']}_${response['id']}";
      final created = appointment.copyWith(
        id: response['id'], 
        hash: response['hash']
      );
      await cacheAppointment(uniqueId, created);
      return true;
    }
    return false;
  }

  Future<bool> updateAppointment(Appointment appointment) async {
    final response = await remote.updateAppointment(appointment);

    if (response != null) {
      final uniqueId = "${appointment.clinicId}_${appointment.id}";
      await local.deleteItem(uniqueId);
      await cacheAppointment(uniqueId, Appointment.fromJson(response));
      return true;
    }
    return false;
  }

  Future<bool> deleteAppointment(int appointmentId, int clinicId) async {
    final response = await remote.deleteAppointment(appointmentId, clinicId);

    if (response != null) {
      final uniqueId = "${clinicId}_$appointmentId";
      await local.deleteItem(uniqueId);
      return true;
    }
    return false;
  }
}
```

## ViewModel Integration with Hive

### Complete ViewModel with Cache Sync

```dart
@riverpod
class AppointmentViewModel extends _$AppointmentViewModel {
  late final Box<Appointment> _hiveBox;
  late final AppointmentRepository _repository;
  late final StreamSubscription<BoxEvent> _hiveSubscription;

  @override
  AsyncValue<List<Appointment>> build() {
    _initialize();
    _load();

    // Return cached data immediately (optimistic UI)
    final cachedAppointments = _repository.getCachedAppointments();
    if (cachedAppointments.isEmpty) return const AsyncValue.loading();

    return AsyncValue.data(cachedAppointments);
  }

  void _initialize() {
    _hiveBox = Hive.box<Appointment>(BoxType.appointmentBox.name);
    _repository = ref.read(appointmentRepositoryProvider);
  }

  Future<void> _load() async {
    _prepareCacheListener();
    await _repository.loadAppointments();
    _syncFromCache();
  }

  void _prepareCacheListener() {
    // Listen to ALL changes in the Hive box
    _hiveSubscription = _hiveBox.watch().listen((_) => _syncFromCache());
    ref.onDispose(() => _hiveSubscription.cancel());
  }

  void _syncFromCache() {
    final appointments = _repository.getCachedAppointments();
    state = AsyncValue.data(appointments);
  }

  Future<void> refresh() async {
    await _repository.loadAppointments();
  }
}
```

**Key Points:**
- `build()` returns cached data immediately for instant UI
- `_load()` syncs with API in background
- `box.watch()` listens for ALL cache changes (add, update, delete)
- `_syncFromCache()` updates state when cache changes
- `ref.onDispose()` cleans up subscription

## Cache Strategies

### 1. Optimistic UI (Recommended)

```dart
// Show cached data immediately, sync in background
@override
AsyncValue<List<T>> build() {
  _initialize();
  _load(); // Background sync
  
  final cached = _repository.getCached();
  return cached.isEmpty 
    ? const AsyncValue.loading() 
    : AsyncValue.data(cached);
}
```

### 2. API-First

```dart
// Wait for API, then cache
@override
Future<AsyncValue<List<T>>> build() async {
  final items = await _repository.loadFromApi();
  await _repository.cacheAll(items);
  return AsyncValue.data(items);
}
```

### 3. Stale-While-Revalidate

```dart
// Show cached, mark as loading while fetching
@override
AsyncValue<List<T>> build() {
  _initialize();
  
  final cached = _repository.getCached();
  if (cached.isNotEmpty) {
    state = AsyncValue.data(cached);
    _load(); // Revalidate in background
  } else {
    _load();
    return const AsyncValue.loading();
  }
  
  return state;
}
```

## Unique ID Strategies

### 1. Composite IDs (Multiple Entities)

```dart
// For items that belong to another entity
final uniqueId = "${parentId}_${itemId}";
// Example: "clinic_123_appointment_456"
```

### 2. Single ID (Global Unique)

```dart
// For globally unique items
final uniqueId = item.id.toString();
```

### 3. UUID (Generated)

```dart
import 'package:uuid/uuid.dart';

final uniqueId = const Uuid().v4();
```

## Hash-Based Sync (Incremental Updates)

Only download items that changed since last sync:

```dart
/// 1. Fetch IDs with hash versions from API
Future<bool> loadAppointments() async {
  final idsWithHash = await remote.fetchAppointmentsIds();
  
  for (var item in idsWithHash) {
    final cached = await getCached(item.id);
    
    // Compare hash to detect changes
    final hasChanged = item.hash != cached?.hash;
    final isMissing = cached == null;
    
    if (hasChanged || isMissing) {
      await loadSingle(item.id); // Only fetch changed items
    }
  }
  
  return true;
}
```

**Benefits:**
- Reduces bandwidth (only changed items)
- Faster sync
- Works with any versioning system (hash, timestamp, version number)

## Reference Guide

Load detailed guides based on what you need:

| Topic | Reference File | Load When |
|-------|----------------|-----------|
| **Setup & Configuration** | [setup.md](references/setup.md) | Initial Hive setup, dependencies, initialization |
| **TypeAdapters** | [type-adapters.md](references/type-adapters.md) | Creating models, generating adapters, typeId management |
| **HiveService Pattern** | [hive-service.md](references/hive-service.md) | Generic cache service, BoxType enum, CRUD operations |
| **Repository with Cache** | [repository-pattern.md](references/repository-pattern.md) | Complete repository examples, sync strategies, mutations |
| **ViewModel Integration** | [viewmodel-integration.md](references/viewmodel-integration.md) | Reactive cache with box.watch(), lifecycle management |
| **Cache Strategies** | [cache-strategies.md](references/cache-strategies.md) | Optimistic UI, API-first, stale-while-revalidate patterns |
| **Sync & Versioning** | [sync-strategies.md](references/sync-strategies.md) | Hash-based sync, incremental updates, conflict resolution |
| **Testing** | [testing.md](references/testing.md) | Mocking Hive, testing repositories, integration tests |
| **Best Practices** | [best-practices.md](references/best-practices.md) | Performance tips, memory management, common pitfalls |

## Quick Decision Guide

**When the user asks about...**

- **"How to setup Hive?"** → Load [setup.md](references/setup.md)
- **"Creating type adapters?"** → Load [type-adapters.md](references/type-adapters.md)
- **"Repository pattern with cache?"** → Load [repository-pattern.md](references/repository-pattern.md)
- **"Reactive cache updates?"** → Load [viewmodel-integration.md](references/viewmodel-integration.md)
- **"Which cache strategy?"** → Load [cache-strategies.md](references/cache-strategies.md)
- **"Sync with API?"** → Load [sync-strategies.md](references/sync-strategies.md)
- **"Testing Hive?"** → Load [testing.md](references/testing.md)

## Common Patterns Checklist

Quick checks for common scenarios:

✅ **Setup**: Init Hive → Register adapters → Open boxes → Use in app  
✅ **Models**: Add @HiveType → Add @HiveField → Run build_runner → Register adapter  
✅ **Repository**: Local CRUD methods → API sync methods → Mutation methods with cache update  
✅ **ViewModel**: Return cached in build() → Setup box.watch() → Sync from cache → Dispose listener  
✅ **IDs**: Use composite for related entities → Use single for global → Always use unique keys  
✅ **Sync**: Fetch IDs with hash → Compare with cached → Only download changed → Update cache  

## Integration with Riverpod

This skill works best with **flutter-riverpod-expert** skill for complete architecture:

- Hive handles **persistent cache layer**
- Riverpod handles **reactive state management**
- Together they create **offline-first reactive architecture**

When creating repositories with Hive cache, always consult both skills for complete patterns.

## File Organization

```
lib/
├── features/{feature_name}/
│   ├── data/
│   │   ├── repository.dart          # Repository with Hive cache
│   │   └── remote_api.dart          # Remote API client
│   ├── models/
│   │   ├── entity.dart              # Model with @HiveType
│   │   └── entity.g.dart            # Generated adapter
│   └── viewmodels/
│       └── entity_viewmodel.dart    # ViewModel with box.watch()
├── core/
│   └── services/
│       └── hive_service.dart        # Generic HiveService<T>
└── shared/
    └── data/
        └── services/                # Shared services with Hive
```

## Code Generation Workflow

1. **Add/edit model** with `@HiveType` and `@HiveField`
2. **Run build_runner**: `dart run build_runner build --delete-conflicting-outputs`
3. **Register adapter** in `HiveService._registerAdapters()`
4. **Open box** in `HiveService._openBoxes()`
5. **Use in repository** via `HiveService<YourModel>(BoxType.yourBox)`

## Performance Tips

1. **Open boxes on startup** - Avoid opening boxes on demand
2. **Use lazy boxes** for large datasets - `Hive.openLazyBox<T>()`
3. **Batch operations** - Use `putAll()` instead of multiple `put()`
4. **Close boxes on dispose** - Only if not using globally
5. **Use compact()** periodically - Reduces box size
6. **Index frequently queried fields** - Custom Box operations

## Common Pitfalls

❌ **Opening boxes repeatedly** - Open once on init  
❌ **Not disposing listeners** - Always use `ref.onDispose()`  
❌ **Changing typeIds/fieldIds** - Breaks existing data  
❌ **Not handling deleted items** - Check for null from `box.get()`  
❌ **Synchronous operations on UI thread** - Use `async` methods  
❌ **Not registering adapters** - Register before opening boxes  
❌ **Conflicting composite IDs** - Ensure uniqueness across entity types  

## Next Steps

After understanding Hive cache basics:

1. Review **flutter-riverpod-expert** for ViewModel patterns
2. Review **flutter-architecture** for repository placement
3. Load specific reference files as needed
4. Implement incremental sync with hash versioning
5. Add error handling and offline detection
6. Implement cache invalidation strategies
