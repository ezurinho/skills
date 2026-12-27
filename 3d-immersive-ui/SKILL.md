# 3D & Immersive UI

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Frontend / Visual

## When to Activate

- Adding 3D elements, product viewers, or interactive scenes to a web page
- Building immersive scroll experiences with depth or parallax
- Using Three.js, React Three Fiber, or WebGL
- Creating hero sections with 3D models, particles, or spatial effects
- Implementing 3D product configurators or visualisation tools
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **React Three Fiber (R3F) is the default for React projects.** Don't use raw Three.js imperative code in React components. R3F provides declarative JSX, automatic disposal, and React lifecycle integration. Use raw Three.js only outside React. ([R3F docs](https://r3f.docs.pmnd.rs/))
2. **Load models as GLTF/GLB.** GLB (binary GLTF) is the web standard for 3D assets -- compact, fast, and supports PBR materials. Use `useGLTF` from drei. Preload models with `useGLTF.preload()`. Compress with gltf-transform or Draco. ([Three.js: Loading Models](https://r3f.docs.pmnd.rs/tutorials/loading-models))
3. **Keep the render loop lean.** `useFrame` runs every frame (60-120fps). Never allocate objects, trigger React state, or do heavy computation inside it. Pre-allocate vectors/quaternions outside the loop. ([R3F: Performance Pitfalls](https://r3f.docs.pmnd.rs/advanced/pitfalls))
4. **Dispose everything on unmount.** Geometries, materials, textures, and render targets leak GPU memory if not disposed. R3F auto-disposes when components unmount, but manual Three.js objects need explicit `dispose()`.
5. **Progressive enhancement.** 3D is an enhancement, not a requirement. Detect WebGL support (`document.createElement('canvas').getContext('webgl2')`). Show a static image fallback if WebGL is unavailable or the device is too slow.
6. **Performance budget: 60fps on mid-range mobile.** Target < 500K triangles, < 20 draw calls, < 10 lights. Test on throttled GPU in DevTools. Use `Stats` from drei to monitor fps/ms/mb in development.
7. **Use drei for common patterns.** OrbitControls, Environment, useGLTF, ScrollControls, Float, Text, Html -- drei provides production-ready abstractions over raw Three.js boilerplate. ([drei GitHub](https://github.com/pmndrs/drei))
8. **Scroll-driven 3D: use ScrollControls from drei.** Map scroll offset (0-1) to camera position, model rotation, or timeline progress inside `useFrame`. Never hijack native scroll.
9. **Respect prefers-reduced-motion.** Disable continuous animations (rotation, float, particles) when reduced motion is preferred. Show static 3D pose instead.
10. **Lazy-load the 3D scene.** Three.js + R3F add ~150KB+ to the bundle. Dynamic-import the Canvas component so it only loads when the 3D section is visible.

## Library Stack

| Library | Purpose | Size |
|---|---|---|
| `three` | Core 3D engine (WebGL) | ~150KB gz |
| `@react-three/fiber` | React renderer for Three.js | ~35KB gz |
| `@react-three/drei` | Helpers (controls, loaders, effects, text) | Tree-shakeable |
| `@react-three/postprocessing` | Post-processing effects (bloom, DOF, vignette) | Tree-shakeable |
| `leva` | GUI controls for tweaking scene params in dev | Dev only |

## Material Selection Guide

| Material | Use for | Performance |
|---|---|---|
| MeshStandardMaterial | PBR (realistic) -- product viz, hero models | Medium |
| MeshPhysicalMaterial | Glass, clearcoat, transmission -- premium feel | Heavy |
| MeshBasicMaterial | Unlit -- particles, wireframes, backgrounds | Cheapest |
| MeshMatcapMaterial | Stylised look without lights -- fast and pretty | Cheap |
| ShaderMaterial | Custom effects -- gradient, noise, distortion | Varies |

## Anti-Patterns (never do)

- Raw Three.js in React components (use R3F)
- Object allocation inside useFrame (pre-allocate outside)
- React setState inside useFrame (causes full re-render per frame)
- Missing WebGL fallback (breaks on old devices)
- Loading OBJ/FBX on the web (use GLTF/GLB)
- > 1M triangles without LOD (level of detail)
- Post-processing on every scene (use only for hero/showcase)
- Continuous animation without reduced-motion check
- Loading 3D assets eagerly on page load (lazy-load)

## File Map

| What | File | Use for |
|---|---|---|
| R3F scene setup | `templates/r3f-scene-setup.tsx` | Canvas, camera, lights, controls, loading |
| 3D product viewer | `templates/product-viewer.tsx` | GLTF model, orbit, environment, annotations |
| Scroll-driven 3D | `templates/scroll-driven-3d.tsx` | ScrollControls, camera animation, timeline |
| Depth & parallax | `templates/depth-parallax.tsx` | CSS 3D, layered parallax, perspective effects |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/immersive-hero.tsx` | Hero section with 3D model + scroll animation |

## Quality Gate

Before shipping any 3D feature:

- [ ] Using R3F (not raw Three.js) in React projects
- [ ] Models in GLTF/GLB format, compressed (Draco/gltf-transform)
- [ ] No allocations or setState inside useFrame
- [ ] WebGL fallback image for unsupported devices
- [ ] 60fps on mid-range mobile (< 500K tris, < 20 draw calls)
- [ ] drei used for controls, loaders, and common patterns
- [ ] 3D Canvas lazy-loaded (not in initial bundle)
- [ ] prefers-reduced-motion respected
- [ ] Textures power-of-2 and reasonable resolution (max 2048px)
- [ ] All geometries/materials/textures disposed on unmount

## Authoritative Sources

| Topic | Source |
|---|---|
| Three.js docs | [threejs.org/docs](https://threejs.org/docs/) |
| Three.js manual | [threejs.org/manual](https://threejs.org/manual/) |
| MeshStandardMaterial (PBR) | [threejs.org/docs/MeshStandardMaterial](https://threejs.org/docs/pages/MeshStandardMaterial.html) |
| React Three Fiber | [r3f.docs.pmnd.rs](https://r3f.docs.pmnd.rs/) |
| R3F: Canvas | [r3f.docs.pmnd.rs/api/canvas](https://r3f.docs.pmnd.rs/api/canvas) |
| R3F: Hooks (useFrame, useLoader) | [r3f.docs.pmnd.rs/api/hooks](https://r3f.docs.pmnd.rs/api/hooks) |
| R3F: Loading Models | [r3f.docs.pmnd.rs/tutorials/loading-models](https://r3f.docs.pmnd.rs/tutorials/loading-models) |
| R3F: Performance Pitfalls | [r3f.docs.pmnd.rs/advanced/pitfalls](https://r3f.docs.pmnd.rs/advanced/pitfalls) |
| drei (helpers library) | [github.com/pmndrs/drei](https://github.com/pmndrs/drei) |
| MDN: WebGL API | [MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API) |

See `references/sources.md` for expanded notes.
