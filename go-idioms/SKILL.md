---
name: go-idioms
description: Writes and reviews Go code for idiomatic style, error handling, concurrency safety, context usage, and performance, following Effective Go and common community practice. Use when writing or reviewing Go code, or when the user asks to make Go code more idiomatic.
---

# Idiomatic Go

Write Go that looks like the standard library: simple, explicit, and boring in a good way.

## Before writing

Check `go.mod` for the Go version (don't use features newer than it) and follow the project's existing patterns for logging, errors, config, and dependency injection. Run `gofmt`/`goimports`, `go vet ./...`, and `golangci-lint run` if the project has a config for it.

## Errors

- Return errors; don't panic except for truly unrecoverable programmer errors at init.
- Wrap with context using `%w`: `fmt.Errorf("load user %d: %w", id, err)`. Messages are lowercase with no trailing punctuation, and don't repeat "failed to" at every level.
- Handle each error once: either log it or return it, not both.
- Use `errors.Is` / `errors.As`, never string comparison. Export sentinel errors (`var ErrNotFound = errors.New("not found")`) or typed errors only when callers need to branch on them.
- Don't ignore errors silently; if you really mean to, write `_ = f.Close()` with a comment.

## API design

- Accept interfaces, return concrete types. Define small interfaces at the **consumer** side, not next to the implementation.
- `ctx context.Context` is the first parameter of anything that does I/O or may block; never store it in a struct.
- Make the zero value useful when possible; use constructors (`NewX`) when invariants are needed; functional options for many optional settings.
- Avoid stutter: `user.Service`, not `user.UserService`. Package names are short, lowercase, and not `util`/`common`/`helpers`.
- Keep exported surface small; document every exported identifier with a sentence that starts with its name.

## Concurrency

- Every goroutine has a clear owner and a way to stop (context cancellation or a closed channel). Leaked goroutines are bugs.
- Use `errgroup.Group` (with `SetLimit`) for fan-out work that can fail; `sync.WaitGroup` when it can't.
- Protect shared state with a `sync.Mutex` next to the fields it guards; don't copy structs that contain mutexes (pass pointers).
- The sender closes a channel, never the receiver. Prefer unbuffered channels unless you can explain the buffer size.
- Run tests with `-race`.

## Performance (measure first)

- Preallocate slices and maps when the size is known: `make([]T, 0, n)`.
- `strings.Builder` for building strings in loops; avoid `fmt.Sprintf` in hot paths.
- Reuse `http.Client` (it's safe for concurrent use) and set timeouts; always `defer resp.Body.Close()`.
- Don't use `defer` inside long loops; wrap the body in a function.
- Benchmark with `go test -bench . -benchmem` and profile with `pprof` before optimizing.

## Testing

Table-driven tests with `t.Run` subtests, `t.Helper()` in helpers, `t.Cleanup` for teardown, `t.Parallel()` where safe, `testdata/` for fixtures, and `httptest` for HTTP code.

## Common review findings

- `for` loop variables captured by goroutines (fixed in Go 1.22+; still matters for older `go.mod` versions)
- `time.After` in a long-running `select` loop (use a `time.Timer`)
- Nil map writes, nil interface vs. typed nil pointer in `error` returns
- `json` struct tags missing or fields unexported
- Unbounded `io.ReadAll` on request bodies (use `http.MaxBytesReader`)
