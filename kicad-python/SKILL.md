---
name: kicad-python
description: KiCad IPC API plugin development using kicad-python bindings. Use when developing KiCad plugins, working with KiCad's IPC API, automating PCB tasks, manipulating board elements (footprints, tracks, vias, pads), or creating KiCad toolbar actions. Covers plugin structure (plugin.json), connection setup, board manipulation, commits, and debugging.
---

# KiCad IPC API Plugin Development

## Overview

This skill provides guidance for developing KiCad plugins using the IPC API and the official `kicad-python` bindings. The IPC API allows third-party applications to interact with a running instance of KiCad's PCB editor, enabling automation of PCB tasks, custom tooling, and workflow extensions.

**Key constraints (KiCad 9.0):**
- API currently supports PCB editor only (not schematic editor)
- Requires running KiCad GUI (no headless mode)
- Synchronous API (events handled sequentially on UI thread)
- Python plugins run in isolated virtual environments managed by KiCad

## Quick Start

### 1. Basic plugin structure

```
my-plugin/
├── plugin.json          # Plugin metadata (required)
└── __init__.py          # Plugin entry point
```

### 2. Minimal plugin.json

```json
{
  "identifier": "com.example.my-plugin",
  "name": "My Plugin",
  "description": "Brief description",
  "version": "1.0.0",
  "status": "stable",
  "maintainer": {
    "name": "Your Name",
    "contact": "you@example.com"
  },
  "license": "MIT",
  "tags": ["pcb"],
  "kicad_version": {
    "min": "9.0"
  },
  "python": {
    "requires": ["kicad-python>=0.3.0"]
  },
  "actions": [
    {
      "identifier": "com.example.my-plugin.action",
      "name": "My Action",
      "description": "What this action does",
      "type": "python",
      "entrypoint": "__init__.py",
      "args": []
    }
  ]
}
```

See [references/plugin-structure.md](references/plugin-structure.md) for complete plugin.json schema.

### 3. Basic Python plugin

```python
import os
from kipy import KiCad
from kipy.board_types import Track, Via
from kipy.util.units import from_mm, to_mm

def main():
    # Connect to KiCad using environment variables set by KiCad
    socket = os.environ.get("KICAD_API_SOCKET")
    token = os.environ.get("KICAD_API_TOKEN")

    kicad = KiCad(socket_path=socket, token=token)

    # Get the active board
    board = kicad.get_boards()[0]

    # Start a commit (groups changes into single undo operation)
    commit = board.begin_commit()

    try:
        # Do work here
        tracks = board.get_tracks()
        print(f"Board has {len(tracks)} tracks")

        # Push commit when done
        commit.push()
    except Exception as e:
        # Drop commit on error
        commit.drop()
        raise

if __name__ == "__main__":
    main()
```

## Connection and Setup

### Connecting to KiCad

When KiCad launches a plugin, it sets environment variables:
- `KICAD_API_SOCKET`: Path to the IPC socket
- `KICAD_API_TOKEN`: Authentication token for this KiCad instance

```python
import os
from kipy import KiCad

socket = os.environ.get("KICAD_API_SOCKET")
token = os.environ.get("KICAD_API_TOKEN")

kicad = KiCad(socket_path=socket, token=token)
```

### Getting the active board

```python
# Get all open boards
boards = kicad.get_boards()

# Typically work with the first (active) board
board = boards[0]

# Get board info
print(f"Board: {board.document.path}")
```

### Working with projects

```python
project = board.get_project()

# Get text variables
variables = project.get_text_variables()

# Expand text variables
expanded = project.expand_text_variables("${PROJECT_NAME}")

# Get net classes
net_classes = project.get_net_classes()
```

## Commit Pattern

**Important:** Always use commits to group changes. Without commits, each change creates a separate undo step.

```python
# Start a commit
commit = board.begin_commit()

try:
    # Make changes
    item = board.create_items(...)
    board.update_items(...)

    # Commit changes (makes them visible and undoable as one operation)
    commit.push()
except Exception as e:
    # Cancel changes on error
    commit.drop()
    raise
```

**Using context managers:**

```python
# Commit will automatically push on success or drop on exception
with board.begin_commit() as commit:
    # Make changes
    board.create_items(...)
    board.update_items(...)
```

## Common Operations

### Reading board elements

```python
# Get footprints
footprints = board.get_footprints()
for fp in footprints:
    print(f"Footprint: {fp.reference} at ({fp.position.x}, {fp.position.y})")

# Get tracks
tracks = board.get_tracks()
arc_tracks = [t for t in tracks if isinstance(t, ArcTrack)]

# Get vias
vias = board.get_vias()

# Get pads
pads = board.get_pads()

# Get zones
zones = board.get_items(BoardItem.BIT_Zone)

# Get nets
nets = board.get_nets()
for net in nets:
    print(f"Net: {net.name} (code: {net.code})")
```

### Creating board elements

```python
from kipy.board_types import Track, Via, BoardText
from kipy.geometry import Vector2
from kipy.util.units import from_mm

with board.begin_commit() as commit:
    # Create a track
    track = Track()
    track.start = Vector2(from_mm(10), from_mm(10))
    track.end = Vector2(from_mm(20), from_mm(10))
    track.width = from_mm(0.25)
    track.layer = BoardLayer.BL_F_Cu
    track.net = nets[0]  # Assign to a net

    board.create_items(track)

    # Create text
    text = BoardText()
    text.text = "Hello KiCad"
    text.position = Vector2(from_mm(50), from_mm(50))
    text.layer = BoardLayer.BL_F_SilkS

    board.create_items(text)
```

### Modifying board elements

```python
with board.begin_commit() as commit:
    tracks = board.get_tracks()

    for track in tracks:
        # Change track width
        track.width = from_mm(0.5)

    # Update all tracks at once
    board.update_items(tracks)
```

### Deleting board elements

```python
with board.begin_commit() as commit:
    vias = board.get_vias()

    # Delete specific vias
    board.delete_items([v for v in vias if condition])
```

### Working with selections

```python
# Get current selection
selected = board.get_selection()

# Clear selection
board.clear_selection()

# Add items to selection
board.add_to_selection(items)

# Set selection
board.set_selection(items)
```

### Units and coordinates

All distances in the API are in nanometers (64-bit integers). Use utility functions:

```python
from kipy.util.units import from_mm, to_mm

# Convert mm to nanometers
position_nm = from_mm(10.5)

# Convert nanometers to mm
position_mm = to_mm(position_nm)

# Coordinates use Vector2
from kipy.geometry import Vector2
pos = Vector2(from_mm(10), from_mm(20))
```

## Plugin Configuration

### Plugin directory structure

Plugins live in `${KICAD_DOCUMENTS_HOME}/<version>/plugins/`:
- Windows: `C:\Users\<username>\Documents\KiCad\<version>\plugins`
- macOS: `/Users/<username>/Documents/KiCad/<version>/plugins`
- Linux: `~/.local/share/KiCad/<version>/plugins`

### plugin.json template

Use the template in [assets/plugin.json.template](assets/plugin.json.template) as a starting point.

**Key fields:**
- `identifier`: Unique reverse-domain identifier (e.g., `com.example.my-plugin`)
- `actions`: Array of toolbar actions this plugin provides
- `python.requires`: Python dependencies (installed in plugin's virtual environment)
- `kicad_version`: Min/max KiCad version compatibility

See [references/plugin-structure.md](references/plugin-structure.md) for complete schema.

### Multiple actions

A single plugin can provide multiple toolbar actions:

```json
{
  "actions": [
    {
      "identifier": "com.example.my-plugin.action1",
      "name": "Action 1",
      "entrypoint": "action1.py"
    },
    {
      "identifier": "com.example.my-plugin.action2",
      "name": "Action 2",
      "entrypoint": "action2.py"
    }
  ]
}
```

### Python dependencies

KiCad automatically manages a virtual environment for each plugin:

```json
{
  "python": {
    "requires": [
      "kicad-python>=0.3.0",
      "numpy>=1.20.0",
      "scipy>=1.7.0"
    ]
  }
}
```

Virtual environments are located in:
- macOS: `~/Library/Caches/KiCad/<version>/python-environments/<plugin_identifier>`
- Windows: `C:\Users\<username>\AppData\Local\KiCad\<version>\python-environments\<plugin_identifier>`
- Linux: `~/.cache/KiCad/<version>/python-environments/<plugin_identifier>`

## Debugging

### Enable debug output

Set environment variables before launching KiCad:

```bash
# Windows: Required to show console output
set KICAD_ALLOC_CONSOLE=1

# Enable tracing system
set KICAD_ENABLE_WXTRACE=1
set WXTRACE=KICAD_API

# Then launch KiCad
```

### Enable API logging

Create/edit `kicad_advanced` in your KiCad config directory:

```
EnableAPILogging=1
```

This creates `${KICAD_DOCUMENTS_HOME}/<version>/logs/api.log` with all API requests/responses.

**Note:** Disable after debugging as the log can grow large.

### Debug from IDE

1. Activate the plugin's virtual environment:
   ```bash
   # macOS/Linux
   source ~/Library/Caches/KiCad/<version>/python-environments/<plugin_id>/bin/activate

   # Windows
   %LOCALAPPDATA%\KiCad\<version>\python-environments\<plugin_id>\Scripts\activate
   ```

2. Set environment variables manually (or read from running KiCad process)

3. Run your plugin script from the IDE with debugger attached

See [references/debugging.md](references/debugging.md) for detailed debugging guide.

## Advanced Topics

### Layer management

```python
from kipy.proto.board.board_types import BoardLayer

# Get enabled layers
enabled = board.get_enabled_layers()

# Get copper layer count
copper_count = board.get_copper_layer_count()

# Get active layer
active = board.get_active_layer()

# Work with specific layers
track.layer = BoardLayer.BL_F_Cu  # Front copper
track.layer = BoardLayer.BL_B_Cu  # Back copper
track.layer = BoardLayer.BL_In1_Cu  # Inner layer 1
```

### Geometry operations

```python
from kipy.geometry import (
    Vector2, Box2, arc_center, arc_radius,
    arc_angle, normalize_angle_degrees
)

# Bounding boxes
bbox = board.get_item_bounding_box(item)
print(f"Box: ({bbox.position.x}, {bbox.position.y}) "
      f"size ({bbox.size.x}, {bbox.size.y})")

# Arc geometry
center = arc_center(arc)
radius = arc_radius(arc)
angle = arc_angle(arc)
```

### Padstack operations

```python
# Check pad presence on layers
presence = board.check_padstack_presence_on_layers(
    pads=[pad1, pad2],
    layers=[BoardLayer.BL_F_Cu, BoardLayer.BL_B_Cu]
)

# Get pad shapes as polygons
polygons = board.get_pad_shapes_as_polygons(
    pads=pads,
    layer=BoardLayer.BL_F_Cu
)
```

### Net class operations

```python
# Get net class for specific nets
net_classes = board.get_netclass_for_nets([net1, net2])

# Filter nets by net class
default_nets = board.get_nets(netclass_filter="Default")
```

## Common Patterns

For detailed code examples and patterns, see [references/common-patterns.md](references/common-patterns.md), including:
- Grid placement of components
- Track width modification
- Via replacement
- Text generation
- Geometric transformations

## Error Handling

```python
from kipy.errors import ApiError, ConnectionError

try:
    kicad = KiCad(socket_path=socket, token=token)
    board = kicad.get_boards()[0]
except ConnectionError as e:
    print(f"Failed to connect to KiCad: {e}")
    sys.exit(1)
except ApiError as e:
    print(f"API error: {e}")
    sys.exit(1)
```

## Resources

### Documentation
- Official kicad-python docs: https://docs.kicad.org/kicad-python-main/
- KiCad API dev docs: https://dev-docs.kicad.org/en/apis-and-binding/
- PyPI package: https://pypi.org/project/kicad-python/

### Bundled references
- [references/plugin-structure.md](references/plugin-structure.md) - Complete plugin.json schema
- [references/debugging.md](references/debugging.md) - Debugging setup and tips
- [references/common-patterns.md](references/common-patterns.md) - Code examples for typical tasks

### Assets
- [assets/plugin.json.template](assets/plugin.json.template) - Template plugin.json file
