---
name: buddydock-reapply
description: Reapply and verify Francesco's saved BuddyDock macOS icon pack. Use when the user asks to restore, refresh, fix, or reapply Dock icons after an app update or icon reset, especially when they mention BuddyDock or the claymation black-and-white icons.
---

# Reapply BuddyDock Icons

Use the installed BuddyDock command to restore the existing icon pack. Do not generate new icons or run the AI styling workflow.

## Workflow

1. Confirm `buddydock` is available. If it is not, run the project-local CLI from the BuddyDock repo checkout with `bun run buddydock`.
2. Run the reapply operation outside the filesystem sandbox because it updates `/Applications` metadata and refreshes Finder and Dock:

   ```sh
   buddydock reapply
   ```

3. Treat the summary as successful when it reports applied Finder icons, configured native icons, or preserved protected apps that already have a custom icon.
4. If a protected app has no custom icon, ask the user to run this from an interactive terminal:

   ```sh
   buddydock reapply --sudo
   ```

   macOS may require both an administrator password and App Management permission for that terminal. Do not attempt to bypass the privacy control.
5. Verify Finder-managed apps with `fileicon test "/Applications/<App>.app"`. Verify Ghostty by checking that its config contains `macos-icon = custom` and points to the BuddyDock icon.

Use `--pack <directory>` only when the user names another saved pack. Use `--applications-directory <directory>` only for a nonstandard Applications folder.
