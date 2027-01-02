---
name: Y2Kwastaken__Marginalia
description: PaperMC plugin work — writing, building, and debugging Paper/Spigot/Bukkit server plugins (plugin.yml, Brigadier commands, event listeners, Adventure/MiniMessage, inventories, PDC, scheduler, Folia, particles, paper-api Gradle setup). Use for any Paper, Spigot, Bukkit, Folia, or Adventure plugin question.
---

# marginalia

For writing a plugin — code that runs *on* a Paper server (`JavaPlugin`, `plugin.yml`, a
`paper-api` dependency, events, commands, a `plugins/` folder) — go to
[plugin-dev/OVERVIEW.md](plugin-dev/OVERVIEW.md).

**Do not answer from memory.** Paper moves fast, and recalled Bukkit-era patterns are the main
failure mode here. The overview names the ground truth and how to fetch it.

## Out of scope: changing Paper itself

marginalia does not cover contributing to Paper (patch files, `./gradlew applyPatches`,
`paper-server/`, NMS/mappings, PRs on `PaperMC/Paper`). Do not substitute plugin-development
guidance for it — the plugin API is not how you change Paper's internals. Say so plainly and
point at `PaperMC/Paper`'s own `CONTRIBUTING.md`.
