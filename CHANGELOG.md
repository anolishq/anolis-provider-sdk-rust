# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **Breaking** for code that matches on `proto::request::Payload` or
  `proto::response::Payload` without a wildcard arm: both gain `SetWill` and
  `Heartbeat`. The vendored protocol moves from anolis-protocol 1.10.0 to
  1.11.0, which adds them (capability `will`, provisional).
- The SDK does not offer capability `will`. It answers both requests
  `CODE_UNIMPLEMENTED`, or `CODE_FAILED_PRECONDITION` before Hello. It used to
  answer them `CODE_INVALID_ARGUMENT`, as requests with no payload.
- The conformance manifest names a `[deadline_probe]`, so the harness checks
  that a call with an expired deadline changes nothing. The harness's `will`
  tests are listed in `scripts/conformance.py` as expected skips.

## [0.1.2] — 2026-12-19

### Added

- `rust-version = "1.88"`: the SDK uses `let` chains, stable since Rust 1.88,
  so an older toolchain now stops with cargo's version message rather than
  `E0658`. CI checks the workspace on 1.88 itself.

### Fixed

- `--config-schema` writes `provider_version`, and a nested config type is
  written inline rather than through `$ref`. The workbench refused to import a
  provider's schema for either reason (anolishq/anolis-protocol#119).

## [0.1.1] — 2026-11-15

### Added

- `Args` implements `FromIterator<(K, V)>` for names that convert into a
  `String` and values that convert into a `Value`, so a provider can call its
  own `call` with arguments in its tests. These arguments are not validated;
  in a session the SDK still validates every call before `call` runs (#5).

## [0.1.0] — 2026-11-15

### Added

- The SDK: declare device types (signals, functions, arguments, results) as
  data and implement `devices`, `read` and `call` on a `Provider`. The SDK
  handles framed stdio, the Hello gate, request dispatch, the default signal
  set, timestamps and quality, argument validation, declared results,
  deadlines, `WaitReady`, `GetHealth` and the executable-profile command line.
- Call deadlines as semantics §8.4 states them. An expired deadline is
  refused before the function runs. A call is given its deadline in
  `CallContext`, so it can stop early, and when the deadline passes during the
  call the response is `CODE_DEADLINE_EXCEEDED` with `side_effects = possible`,
  even when the call itself returned an error, which is kept in the
  `call_error` detail. The C++ and Python SDKs send the call's own error
  unchanged in that case (anolishq/anolis-provider-sdk#82).
- The config is typed: `Provider::Config` is deserialized with serde, and its
  JSON Schema, derived with schemars, is what `--config-schema` prints and what
  every config is validated against first. A duplicated YAML key, a NaN or
  infinity, a non-string key and a config that is not a mapping are refused.
- A reference provider (`anolis-provider-reference`, the Python SDK's
  synthetic counter). It passes the anolis-protocol 1.10.0 conformance harness
  at level 2 with no skipped tests (`just test`), and CI runs the harness on
  x86_64 and arm64.
- `proto/`, vendored from the anolis-protocol v1.10.0 release and checked
  against it in CI, with the bindings generated from it committed under
  `src/proto/`, so building needs no `protoc`.
