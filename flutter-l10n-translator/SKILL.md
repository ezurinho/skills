---
name: flutter-l10n-translator
description: Expert in Flutter internationalization (i18n) and localization (l10n). Use when working with ARB files, extracting hardcoded strings from Dart code, adding translations to multiple locales (en/es/pt/it), generating l10n files with 'flutter gen-l10n', managing translation keys, or when the user mentions: translation, localization, l10n, i18n, ARB files, multi-language support, or hardcoded strings that need to be internationalized.
---

# Flutter Localization & Translation Expert

Expert in Flutter internationalization and localization workflows. Specializes in extracting hardcoded strings, managing ARB translation files, and generating localization classes.

## Project Configuration

This project uses Flutter's official l10n system with the following setup:

**Configuration** (`l10n.yaml`):
- **ARB directory**: `lib/modules/localizations/translations/`
- **Template file**: `intl_es.arb` (Spanish is the source language)
- **Output class**: `Loc`
- **Generated files**: `lib/modules/localizations/translations/generated/`
- **Supported locales**: Spanish (es), English (en), Portuguese (pt), Italian (it)

**Translation files**:
- `intl_es.arb` - Spanish (template)
- `intl_en.arb` - English
- `intl_pt.arb` - Portuguese
- `intl_it.arb` - Italian

## Core Workflows

### 1. Extract Hardcoded Strings from Files

When user provides files or directories:

1. **Scan for hardcoded strings**: Look for text literals that should be localized
   - Text in widgets: `Text('Hello')`, `title: 'Welcome'`
   - Button labels, hints, error messages
   - Skip: technical strings (IDs, keys, URLs), empty strings, numbers
   
2. **Identify context**: Note the semantic meaning of each string
   - Button label vs. title vs. error message
   - Plurals vs. singular forms
   - Strings with parameters

3. **Propose translation keys**: Generate semantic key names
   - Use descriptive camelCase: `welcomeMessage`, `loginButton`
   - Group by context: `error_invalidEmail`, `button_continue`
   - For duplicates, add context: `profile_title`, `settings_title`

### 2. Add Translations to ARB Files

For each new translation key:

1. **Add to template** (`intl_es.arb`):
   ```json
   "keyName": "Texto en español"
   ```

2. **Add translations** to all locale files:
   - `intl_en.arb`: English translation
   - `intl_pt.arb`: Portuguese translation
   - `intl_it.arb`: Italian translation

3. **Handle special cases**:
   
   **Parameters** (use ICU syntax):
   ```json
   "greeting": "¡Hola {name}!",
   "@greeting": {
     "placeholders": {
       "name": {"type": "String"}
     }
   }
   ```
   
   **Plurals**:
   ```json
   "itemCount": "{count} {count, plural, one {artículo} other {artículos}}",
   "@itemCount": {
     "placeholders": {
       "count": {"type": "int"}
     }
   }
   ```
   
   **Dates** (use intl format):
   ```json
   "lastUpdate": "Última actualización: {date}",
   "@lastUpdate": {
     "placeholders": {
       "date": {"type": "DateTime", "format": "yMd"}
     }
   }
   ```

4. **Maintain consistency**:
   - Keep translation keys in alphabetical order within sections
   - Use section separators (lines starting with `@@`)
   - Preserve existing metadata fields (`@keyName`)

### 3. Generate Localization Files

After updating ARB files, ALWAYS run:

```bash
flutter gen-l10n
```

This command:
- Validates ARB file syntax
- Generates the `Loc` class and locale-specific implementations
- Creates `missing-translations.json` if translations are incomplete
- Outputs to `lib/modules/localizations/translations/generated/`

**Important**: The user cannot run terminal commands directly. Print the command for them to execute.

### 4. Update Dart Code

Replace hardcoded strings with localized versions:

**Before**:
```dart
Text('Bienvenido')
```

**After**:
```dart
Text(Loc.of(context).welcomeMessage)
```

**With parameters**:
```dart
Text(Loc.of(context).greeting('Miguel'))
```

**Import required**:
```dart
import 'package:alice/modules/localizations/translations/generated/l10n.dart';
```

## Best Practices

### Translation Key Naming

- **Be semantic**: `saveButton` > `btn1`
- **Use context**: `error_invalidEmail` > `invalidEmail`
- **Group logically**: Use prefixes for related keys (`appointment_`, `snackbar_`, `profile_`)
- **Avoid abbreviations**: `appointment` > `appt`

### ARB File Organization

**Section markers** (for readability):
```json
{
  "@@general": "---...",
  "yes": "Sí",
  "no": "No",
  
  "@@errors": "---...",
  "error_network": "Error de red"
}
```

### Translation Quality

- **Match tone**: Formal vs. informal based on existing translations
- **Be concise**: Mobile UI has limited space
- **Test context**: Ensure translations make sense in UI
- **Verify gender/plural**: Some languages require multiple forms

### Common Patterns in This Project

1. **Snackbar messages**: Keys prefixed with `snackbar_`
2. **Appointment types**: Keys prefixed with `appointment_`
3. **Short day names**: `monday_short`, `tuesday_short`, etc.
4. **Status labels**: `pending`, `completed`, `cancelled`

## Workflow Summary

When user says "translate this file" or "add translation for X":

1. **Analyze**: Extract hardcoded strings + propose keys
2. **Add**: Update all 4 ARB files (es, en, pt, it)
3. **Generate**: Print command `flutter gen-l10n`
4. **Update code**: Replace hardcoded strings with `Loc.of(context).keyName`
5. **Verify**: Check no compilation errors

## Common Issues

**Missing translations**:
- Check `missing-translations.json` after generation
- Ensure all locale files have matching keys

**Syntax errors in ARB**:
- Validate JSON format
- Check ICU message syntax for parameters
- Ensure commas are properly placed

**Generated files not updating**:
- Run `flutter clean` then `flutter pub get`
- Re-run `flutter gen-l10n`

## Quick Reference

| Task | Keys to Check |
|------|---------------|
| Buttons | `accept`, `cancel`, `save`, `send`, `apply` |
| Navigation | `back`, `next`, `home`, `go` |
| Time | `date`, `hour`, `monday_short`, `dateAndHour` |
| Status | `pending`, `completed`, `cancelled`, `upcoming`, `past` |
| Actions | `edit`, `delete`, `share`, `copy`, `update` |

## Notes

- Spanish (`intl_es.arb`) is the SOURCE of truth - it's the template
- All other languages translate FROM Spanish
- Section separators (`@@section`) are convention, not required by Flutter
- Metadata fields (`@keyName`) are optional but useful for complex messages
