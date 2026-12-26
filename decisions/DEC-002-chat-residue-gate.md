# DEC-002: chat_residue gate

date: 2026-12-26
status: accepted
spec: none (extends the registry from 0002-design)

## context

text pasted out of a chatbot carries marks that no hand-written file
has: tracking parameters on links, citation tokens, unfilled template
slots. `voice_lint` checks wording and reads only `.md`, `.txt` and
`.rst`, so these pass it.

the starting patterns were the ones in `scripts/lint.py` of the
humanizer project (MIT, copyright 2026 Emmanuel Benami). a scan of 70
repositories with those patterns as written gave 448 placeholder hits
and 9 artefact hits. all 9 artefact hits were identifiers like
`insert_at`, matched by a case-insensitive `INSERT_` pattern. almost all
placeholder hits were array indexing in code (`row[name]`) or markdown
link labels (`[source](...)`). with the narrowed rules below the
expected hit count on that scan is zero for both rules.

## decision

a third gate, `chat_residue`, with two rules. the full token list is in
`catalogue/chat_residue.md`.

- `chat_residue::artefact`, `fail`, any UTF-8 text file. the `INSERT_`
  slot is case-sensitive and must be the whole content of a bracket,
  brace or angle pair.
- `chat_residue::placeholder`, `warn`, `.md`, `.mdx`, `.txt` and `.html`
  only. code fences, inline code and markdown link syntax are skipped.
  it stays a warning because templates use `[name]` on purpose.

the skipped directories are imported from `voice_lint`, so one list
covers both gates and the catalogue can quote the tokens. the module and
the tests build the tokens from split strings so they pass their own
gate.

no new `R-*` requirement id. `spec_check` checks that declared ids are
referenced; nothing requires a spec entry for a new gate.

## consequences

- a consumer opts in by adding `chat_residue` to `gates`. the `demo`
  verb runs every registered gate, so it now lists three.
- artefacts inside `specs`, `decisions`, `catalogue` and `examples` are
  not caught by a root scan.
- a repo that quotes a token on purpose outside those directories will
  fail the gate. there is no per-line opt-out.
