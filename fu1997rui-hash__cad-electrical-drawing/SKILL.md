---
name: fu1997rui-hash__cad-electrical-drawing
description: Use when working on AutoCAD electrical drawings, cabinet layouts, electrical schematic symbols, GB4728 symbol libraries, PLC/servo/control-cabinet CAD drafting, or when another agent needs precise instructions for connecting to AutoCAD 2026 through COM on this workstation.
---

# CAD Electrical Drawing

Use this skill for electrical CAD work on this workstation: cabinet layout drawings, electrical schematics, PLC/servo/control-cabinet drawings, symbol lookup, block reuse, and AutoCAD 2026 automation through COM.

## Fast Start

1. Connect to the already-running AutoCAD 2026 instance through COM:

```powershell
$acad = [Runtime.InteropServices.Marshal]::GetActiveObject('AutoCAD.Application.25.1')
$acad.Visible = $true
```

2. Prefer drawing from existing DWG libraries instead of hand-sketching standard electrical symbols.
3. For a new drawing, first identify whether the need is:
   - **Cabinet/layout/real component appearance**: use the common component library and bottom-plate drawings.
   - **Electrical schematic symbol**: use the GB4728 symbol library.
   - **Standard meaning/checking**: use the national standard figure-set drawings.
4. Preserve the user's active AutoCAD session. Open reference DWGs read-only where practical, and close reference documents without saving.

## Library Priority

Set the main local electrical CAD library root before using library-specific guidance:

`$CAD_ELECTRICAL_LIBRARY_ROOT`

Use these folders in this order:

1. `11-通用元件符号图库`
   - Best for reusable cabinet layout blocks, real component outlines, DIN rail/cabinet elements, terminal strips, breakers, contactors, buttons, sensors, motors, power supplies, and drawing frames.
   - For cabinet drawings, check `底板标准图` first.
2. `10-电气符号库GB4728`
   - Best for GB4728 electrical schematic symbols and standard circuit symbols.
   - Contains both grouped mother drawings and many individual DWG/WMF symbol files.
3. `9-国家标准图集-电气图例`
   - Best for checking standard graph meanings and annotation conventions.
   - Use as a reference source, not the first block source.

Read `references/library-map.md` when you need exact folder/file guidance.

For non-standard automation electrical schematic design, PNG-to-editable-CAD restoration, or engineering logic checks, also read `references/nonstandard-automation-electrical-rules.md`. It contains the project-level rules for sheet layout, power/main/control circuit placement, GB/T anchors, project codes, wiring logic, auxiliary-load sourcing, final QA, and lessons learned from current project iterations. Treat those lessons as active drawing constraints, not optional notes.

When the user asks to improve engineering-level electrical CAD quality using reference drawings, read `references/company-reference-patterns.md`. It captures anonymized structure from industrial automation reference drawings, including multi-sheet organization, PLC/servo/terminal conventions, and reusable checks for automation projects.

## AutoCAD COM Rules

When automating AutoCAD:

- Use `AutoCAD.Application.25.1` first. Fallback ProgIDs that have worked here include `AutoCAD.Application.25` and `AutoCAD.Application`.
- AutoCAD can reject COM calls while busy with `RPC_E_CALL_REJECTED`; use a short retry loop instead of changing approach immediately.
- Keep object references returned by methods. Do not depend on `ModelSpace.Item(index)` for newly created geometry after booleans or deletions.
- For 3D solids, `AddCylinder(center, radius, height)` uses a center point, radius, and scalar height along WCS Z.
- For subtraction booleans, keep the target as the first object: `target.Boolean(2, cutter)` subtracts `cutter` from `target`.
- For move/copy coordinates, pass proper COM points/variants from the language being used; inconsistent point wrapping is a common failure source.
- Avoid `SendCommand` for fragile creation flows when COM methods can create the geometry directly.

Read `references/autocad-com.md` before complex COM automation or when guiding another agent.

## Drafting Style Rules

For cabinet layouts:

- Place components centered on rails, and visually interrupt rail lines where a component sits over the rail rather than drawing rail geometry directly through the component.
- Wire ducts should remain visually unobstructed; components should not cover duct slots.
- Put component labels above components with enough clear vertical space.
- Keep text centered in title blocks, material tables, and symbol tables.
- Use real component-like outlines from existing blocks when available; hand-built simplified symbols are a fallback only.
- Keep side/top/bottom wire ducts in ordinary electrical cabinets unless the user specifies a different enclosure style.

For schematic drawings:

- Use GB4728 symbols where possible.
- Use consistent text height, wire spacing, terminal numbering, and symbol alignment.
- Prefer block insertion/reuse over redrawing each symbol manually.
- Draw from an electrical engineer's viewpoint: extend downstream buses, shift blocks, or enlarge the sheet when a circuit needs space. Do not create bypass-looking routes around breakers, fuses, isolators, contactors, or other protection/control devices just to make a line reach.

For non-standard automation electrical schematics, follow the detailed rule set in `references/nonstandard-automation-electrical-rules.md`.

### Image-to-CAD schematic restoration notes

When restoring a schematic from PNG/JPG into editable CAD, never insert the image as the final drawing. Use it only as visual reference. For standard electrical symbols, do this workflow before hand drawing:

1. Treat the PNG as data first, not just a picture to trace. Before drawing, create a lightweight extraction brief with:
   - page regions: frame, title block, notes, power input, main bus, auxiliary branch, transformers, terminal strips, cabinet layout;
   - component table: tag, type, label text, approximate bounding box, source library symbol;
   - wire table: from, to, route points, wire label, arrow output, PE/ground relationship;
   - junction table: filled dot for real electrical joins, bridge/jump for non-contact crossings, open circle for terminals only;
   - text table: Chinese label, CAD insertion point, text height, alignment, and reserved clearance.
2. Use the extraction brief as the source of truth for CAD generation. Do not draw a component or wire until its expected connection endpoints and labels are known.
3. Search the local DWG libraries by the Chinese device/function name, for example `隔离开关`, `断路器`, `空气开关`, `动合触点`, `接触器触点`, `变压器`, `端子`.
4. Open candidate DWGs read-only through the existing AutoCAD COM session, inspect `ModelSpace` object types and `GetBoundingBox()` extents, then close the reference drawing without saving.
5. Reuse the reference geometry as an inserted block when the DWG contains a clean single symbol. If insertion would bring in unrelated example geometry, recreate the symbol as editable line/circle/arc entities while matching the library geometry and note the source DWG in code comments.
6. Keep all schematic wires/symbols on white layer color 7 unless the user explicitly requests color.
7. Plan label clearance before drawing: place device names, wire specs, terminal numbers, and notes in reserved spaces, then route wires around those regions.
8. For crossings where wires do not connect, use bridge arcs/jumps. For connected wires, add a visible junction dot.
9. Use filled junction dots and filled arrowheads at true wire outputs/line ends when the reference drawing uses them; keep arrowheads clear of labels and component terminals.
10. Treat open circles and filled dots differently: open circles are component terminals/test points; filled dots are electrical junctions. Do not use open circles for newly added wire junctions.
11. Before routing crowded circuits, enlarge the sheet/content area first when needed. Increasing height is preferred for vertical crowding; increasing width is acceptable for long output labels, terminal strips, notes, or horizontal branch routing. Avoid folded wires, flying lines, and cramped doglegs when the PNG/reference shows straight wiring.
12. Every restored wire must physically reach the correct terminal or branch node. Do not stop a line near a symbol and rely on visual proximity. Fan branches, PE branches, transformer taps, and terminal-bar cross-links must be electrically continuous according to the reference.
13. When adding output arrows, draw them as filled triangular CAD geometry connected to the wire centerline. Size them small enough to avoid label overlap and large enough to remain visible at plotting scale.
14. After each pass, save the DWG, verify there are no raster/OLE/underlay objects, and visually inspect the active AutoCAD view for overlap and missed connections.

PNG-to-CAD extraction checks adapted from CAD-to-data workflows:

- Segment the source PNG into functional regions before drawing; use region names in code or notes so later fixes target the right zone.
- For each region, keep separate lists for symbols, wires, text, terminals, junctions, and arrows. This prevents text placement work from hiding missing wires.
- Build a connection table for electrical logic: each row should have source tag/terminal, destination tag/terminal, path style, wire spec text, and whether each intermediate crossing is connected or jumped.
- Run a reverse check after generating CAD: sample every expected connection row and confirm there is actual line geometry from endpoint to endpoint, with filled dots at branch nodes and no raster image dependency.
- When the CAD disagrees with the PNG, fix the extraction brief first, then redraw. Avoid one-off visual patches that do not update the underlying connection model.

Connection QA checklist for image restoration:

- Compare each wire path against the PNG, not just the component placement.
- Verify all real T-junctions and branch takeoffs have filled junction dots.
- Verify all non-contact crossings use bridge arcs/jumps and no junction dot.
- Verify every fan, lamp, PE symbol, transformer terminal, contactor, breaker, terminal strip, and output arrow is actually connected by line geometry.
- If a label or symbol blocks a clean route, resize the drawing area or shift the circuit block before routing; do not compress labels into wires.
- For fan/lamp auxiliary branches, draw the complete loop: supply branch, lamp branch, fan through-wire, lower return loop, and all vertical takeoffs. A fan circle sitting near a wire is not connected unless a wire passes to its terminal/centerline as shown in the reference.
- When a newly added vertical branch leaves a horizontal wire, add a filled junction dot at the T point. If that branch continues to an output arrow or PE symbol, also check the downstream endpoint is continuous.
- When outputs need arrowheads, leave horizontal clearance before labels and use filled arrows on the same centerline as the wire. Do not add oversized arrows that look like standalone shapes.
- If straight reference wiring cannot fit, expand the page/content area horizontally or vertically before routing. Use wider sheets for long right-side labels and taller sheets for stacked transformers, terminal strips, or dense control branches.
- For auxiliary AC/DC loads, keep supply rails separate until the actual load symbol: for example `L1-1 -> lamp -> N1-1` and `L3-1 -> fan -> N1-1`. Do not draw a vertical jumper between positive/phase and neutral/negative rails just because their left endpoints align.
- Auxiliary loads must be fed from an upstream source bus or terminal. A correct local load loop is still incomplete if `L1/L3/N/24V/0V/PE` does not trace back to the main circuit, PLC supply, terminal strip, or documented source.
- Do not create bypass-looking routes around breakers, isolators, fuses, or contactors merely to make a connection. Extend the downstream bus, shift the circuit, or enlarge the sheet so the branch reads as a normal post-device takeoff.

Known symbol sources verified on this workstation:

- `10-电气符号库GB4728\PCCAD7.1电器符号\开关控制保护装置\隔离开关.DWG`: use for QS/knife isolator style, including the slanted blade and mechanical linkage.
- `10-电气符号库GB4728\PCCAD7.1电器符号\开关控制保护装置\断路器1.DWG` and `断路器2.DWG`: use for QF/breaker/air-switch style; include breaker function marks instead of plain switch blades.
- `10-电气符号库GB4728\PCCAD7.1电器符号\开关控制保护装置\动合触点1.DWG`: use for KM/relay normally-open main contacts.
- `10-电气符号库GB4728\PCCAD7.1电器符号\变压器\双绕组变压器2.DWG`: use for two-winding transformer schematic symbols with left/right leads and paired coil arcs.
- `11-通用元件符号图库\电气符号CAD图库\常用空气开关图例.dwg`, `11-通用元件符号图库\底板标准图\常用空气开关图例.dwg`, and `11-通用元件符号图库\元件库2\三极空气开关.dwg`: use as secondary references for practical air-switch/cabinet drawings.

## Useful CAD Documents

The root folder contains three helper documents:

- `CAD快捷指令.xlsx`
- `CAD快捷指令_20200305_155907.xlsx`
- `CAD实用技巧共80条.doc`

The two Excel files are effectively the same shortcut table. The Word document is useful for common AutoCAD troubleshooting and workflow settings:

- `PICKADD` for multi-select behavior.
- `MBUTTONPAN` for mouse-wheel pan behavior.
- `PURGE` / `-PURGE` and `WBLOCK` for file cleanup.
- `REFEDIT` / `REFCLOSE` for editing blocks without exploding.
- `FILEDIA` for restoring file dialogs.
- `MIRRTEXT` for mirrored text behavior.
- `TEXTFILL` for hollow/solid printed text.
- `FONTALT` and `.fmp` mapping for missing Chinese fonts.
- `LAYTRANS` for stubborn layer cleanup.
- `ACAD.PGP` and `REINIT` for command alias updates.

## Handoff Prompt For Other Agents

When asking another agent to take over AutoCAD work, give it this exact starting point:

```text
Connect to the already-running AutoCAD 2026 instance through COM using ProgID AutoCAD.Application.25.1. Use GetActiveObject, not Dispatch, unless no session is running. Preserve the current drawing and do not close the user's documents. If COM returns RPC_E_CALL_REJECTED, retry with short sleeps. Use the local electrical CAD libraries configured as $CAD_ELECTRICAL_LIBRARY_ROOT. For cabinet/layout blocks use 11-通用元件符号图库 first, for GB4728 schematic symbols use 10-电气符号库GB4728, and for standard figure checking use 9-国家标准图集-电气图例.
```

## Verification

Before saying a CAD task is complete:

- Confirm the DWG was saved to the intended path.
- Inspect object count and drawing extents when possible.
- Zoom extents in AutoCAD and visually check layout spacing, label clearance, centered components, and non-overlap.
- For generated cabinet drawings, specifically check rails, ducts, labels, title block/table centering, and component alignment.
