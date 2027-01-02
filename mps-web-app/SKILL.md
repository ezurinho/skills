---
name: mps-web-app
description: Scaffold or build a MATLAB Production Server (MPS) web app that serves static files via web request handler functions. Use this skill whenever the user mentions MPS, MATLAB Production Server, MPS web app, scaffolding an MPS project, building a CTF archive, static file serving on MPS, URL routing with redirects/rewrites/error pages, or packaging a web app for MATLAB Production Server deployment.
disable-model-invocation: true
argument-hint: "[scaffold|build]"
allowed-tools: Read Write Edit Bash(buildtool *) Glob Grep
---

# MATLAB Production Server Web App — Static File Handler

This skill helps you scaffold and build MATLAB Production Server web applications
that serve static files (HTML, CSS, JS, images) using the
[web request handler](https://www.mathworks.com/help/mps/server/use-web-handler-for-custom-routes-and-custom-payloads.html)
function interface.

## Mode Detection

1. Check if `handlers/staticFileHandler.m` exists in the working directory.
2. If it does NOT exist (or the user passed `scaffold`): run **Scaffold Mode**.
3. If it exists (or the user passed `build`): run **Build Mode**.

---

## Scaffold Mode

Create all project files from the templates below. Adapt the content to the
user's requirements if they describe a specific app (different pages, routes,
etc.), but keep the same architecture.

### Project Structure

```
<project>/
  buildfile.m              % MATLAB buildtool (clean, routes, build tasks)
  htaccess.config.json     % URL rules: redirects, rewrites, error pages
  public/                  % Static files served to clients
    index.html
    css/styles.css
    js/app.js
    errors/not-found.html
  handlers/                % MPS web request handler functions
    staticFileHandler.m    % Main web request handler
    redirectHandler.m      % Redirect handler for 301/302 responses
    getMimeType.m          % MIME type lookup helper
    generateRoutes.m       % Build-time config processor
    routes.json            % Generated route table (do not edit by hand)
    .htaccess.json         % Generated runtime config (do not edit by hand)
  tests/                   % Unit tests (not deployed)
    TestStaticFileHandler.m
```

### Archive Naming

The CTF archive name is defined once in the `archiveName()` helper function in
`buildfile.m`. This name is passed to `generateRoutes` so the `component` field
in `routes.json` matches. **MPS requires `component` to equal the archive name
exactly, and archive names must be valid MATLAB identifiers** (no hyphens,
spaces, or leading digits). When scaffolding, derive the archive name from the
project directory name, converting hyphens to camelCase (e.g. `my-app` becomes
`myApp`).

### Architecture

**Web request handler API** (MATLAB Production Server):

- Handler signature: `function response = handler(request)`
- `request` struct fields: `ApiVersion` (double 1x3), `Body` (uint8 1xN),
  `Headers` (cell Nx2), `HttpVersion` (double 1x2), `Method` (char), `Path` (char)
- `response` struct fields (all optional): `ApiVersion` (double 1x3),
  `Body` (uint8 1xN), `Headers` (cell Nx2), `HttpCode` (double), `HttpMessage` (char)

**Build pipeline:**

1. `generateRoutes` reads `htaccess.config.json` and produces `handlers/routes.json` + `handlers/.htaccess.json`
2. `buildfile.m` packages everything into a `.ctf` archive via `compiler.build.productionServerArchive`
3. Redirect rules become separate route entries dispatched to `redirectHandler`
4. The `/static/*` catch-all dispatches to `staticFileHandler`
5. All route entries use the archive name as the `component` value (MPS requirement)

**Runtime flow:**

1. MPS matches request URL against `routes.json` (first match wins)
2. Redirect handler returns 301/302 with `Location` header
3. Static file handler strips `/static/` prefix, applies rewrites, reads file,
   sets MIME type, returns response
4. Custom error pages served for configured status codes

### `htaccess.config.json` Schema

All sections are optional:

- **redirects**: `match` is ECMAScript regex on full request path; `destination`
  supports `$1`/`$2` capture groups; use relative paths (MPS serves the app
  under the archive name prefix, so absolute paths skip the archive route);
  `statusCode` is 301 (default) or 302
- **rewrites**: `match` is regex on path AFTER `/static/` prefix is stripped;
  `serve` is relative to `public/`; supports capture groups
- **errorPages**: HTTP status code string mapped to file path relative to `public/`
- **directoryIndex**: filename served for empty/root path requests

See [templates/htaccess.config.json](templates/htaccess.config.json) for an example.

### File Templates

When scaffolding, read each template file and write it to the corresponding
project location. You may adjust the HTML/CSS/JS content to match the user's
app, but preserve the MATLAB handler logic, build pipeline, and
`htaccess.config.json` schema exactly.

| Project file                     | Template                                                                           |
| -------------------------------- | ---------------------------------------------------------------------------------- |
| `buildfile.m`                    | [templates/buildfile.m](templates/buildfile.m)                                     |
| `htaccess.config.json`           | [templates/htaccess.config.json](templates/htaccess.config.json)                   |
| `handlers/staticFileHandler.m`   | [templates/handlers/staticFileHandler.m](templates/handlers/staticFileHandler.m)    |
| `handlers/redirectHandler.m`     | [templates/handlers/redirectHandler.m](templates/handlers/redirectHandler.m)        |
| `handlers/getMimeType.m`         | [templates/handlers/getMimeType.m](templates/handlers/getMimeType.m)                |
| `handlers/generateRoutes.m`      | [templates/handlers/generateRoutes.m](templates/handlers/generateRoutes.m)          |
| `public/index.html`              | [templates/public/index.html](templates/public/index.html)                         |
| `public/css/styles.css`          | [templates/public/css/styles.css](templates/public/css/styles.css)                 |
| `public/js/app.js`               | [templates/public/js/app.js](templates/public/js/app.js)                           |
| `public/errors/not-found.html`   | [templates/public/errors/not-found.html](templates/public/errors/not-found.html)   |
| `tests/TestStaticFileHandler.m`  | [templates/tests/TestStaticFileHandler.m](templates/tests/TestStaticFileHandler.m)  |

---

## Build Mode

When the project already exists, guide the user through building and deploying.

1. Tell the user to open MATLAB in the project directory and run:
   - `buildtool build` to generate routes + package the CTF archive
   - `buildtool routes` to regenerate routes/config only (after editing `htaccess.config.json`)
   - `buildtool clean` to remove build artifacts
2. The output archive is at `build/staticFileHandler/staticFileHandler.ctf`
3. Deploy by copying the CTF to the MPS `auto_deploy` folder

### Testing

The scaffolded project includes a `matlab.unittest` test class at `tests/TestStaticFileHandler.m`.
Run from the project root:

```matlab
results = runtests('tests/TestStaticFileHandler');
disp(results)
```

The tests verify: successful file serving, directory index, MIME types, 404 for
missing files, 405 for non-GET methods, path traversal blocking, query string
stripping, and redirect behavior.

---

## Helping Users Configure `htaccess.config.json`

When users ask to add redirects, rewrites, error pages, or change the directory
index, edit `htaccess.config.json` directly. Remind them to rebuild with
`buildtool build` after changes.

Key rules:

- Redirect `match` patterns are tested against the FULL request path (e.g. `^/old-page$`)
- Rewrite `match` patterns are tested AFTER the `/static/` prefix is stripped
- Error page paths are relative to `public/`
- `jsondecode` prefixes numeric JSON keys with `x` (e.g. `"404"` becomes field `x404`)
