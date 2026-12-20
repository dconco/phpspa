# PhpSPA — guide for AI tools

Read this first. Docs are Markdown in `docs/`; read them raw, or via the generated `llms.txt` / `llms-full.txt` on the docs site, do not scrape the rendered JS site.

## Layout
- `app/client/` — public API: `App.php`, `Component.php`, `DOM.php`, `Component/` hooks
  (useState, useEffect, useFetch, useFunction, createState, Link, Navigate, import, csrf), `Http/`, `Compression/`
- `app/core/` — engine: `Impl/RealImpl/AppImpl.php` (2231 lines, run/render/HTTP),
  `ComponentImpl.php`, `Utils/Formatter/` (ComponentTagFormatter, FormatBracketInterpolation,
  FormatComponent, LinkTagFormatter), `Helper/` (ComponentParser, ComponentScope,
  ComponentValueCodec, StateManager, SessionHandler), `Router/`, `Http/`, compression
- `app/interfaces/`, `app/exceptions/`
- `src/` — C++ compressor (FFI), JS client `src/script/phpspa.js`, Rust oxc minifier
- `docs/` — 41 Markdown files (MkDocs).
- `examples/`, `tests/`, `testing/`
- PHP ^8.4, PSR-4 PhpSPA\ -> app/client/, PhpSPA\Core\ -> app/core/

## How rendering works today (web)
1. `App::__construct(layout)` reads HttpRequest path. `attach(Component)` registers
   components with routes. `AppImpl::run()` is HTTP-centric: static files, CORS,
   PhpSPA asset/state requests, prefix routers, then runComponent() per component,
   compress HTML, print, exit.
2. Component = function/class __render/variable callable returning a STRING (heredoc).
   `ComponentTagFormatter::format(string $dom): string` regex-matches
   `<Name ...>children</Name>` / `<Name />`, dot = namespace separator, `::` = method,
   `$`/`@` prefix = variable component from ComponentScope/globals.
3. Children are formatted FIRST (recursion), passed as `children` attribute.
   Attributes parsed by ComponentParser: only `name="value"` pairs.
   Rich values pass via ComponentValueCodec (serialize + base64 + HMAC).
4. Tag resolves to function/class/variable, called at runtime with attributes as
   named arguments: `call_user_func_array($component, $attributes)`.
   Result MUST be string (requireStringComponentResult) or it throws.
   format() repeats until the string stops changing.
5. `{{ expr }}` bracket interpolation becomes `<?php print_r(expr); ?>` in template
   content (FormatBracketInterpolation). It prints a value; it does not bind a closure.
6. State: `useState(key, default)` -> StateManager backed by SESSION storage.
   `$state()` reads, `$state($v)` writes, `__toString` for heredoc interpolation,
   `map()` for arrays. Browser JS calls setState(), server re-renders via
   PHPSPA_REQUEST requests. No in-process reactivity signal.
7. Routing is HTTP: request_uri, route patterns, Link/Navigate components,
   preload/targetID for multi-section layouts.
