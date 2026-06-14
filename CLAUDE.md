# Coding Standards (in priority order)

## 1. Naming (highest priority)

Favor fully descriptive, intention-revealing names over short ones, per
McConnell's *Code Complete* naming principles, adapted for AI-generated code:

- **Public/exported functions, classes, and module-level names**: use complete,
  unambiguous names that describe what they do and (for functions returning
  values) what they return. Prefer length over ambiguity.
  - Good: `calculate_total_invoice_amount_including_tax`
  - Avoid: `calc_total`, `process_invoice`

- **Function signatures**: if a fully descriptive name makes a signature hard
  to scan, prefer a clear name over a maximally long one — but never sacrifice
  clarity for brevity. When in doubt, choose the longer name.

- **Local variables in small scopes** (a few lines, single loop body): short
  names are fine if context makes meaning obvious (`i`, `j` in a tight loop;
  `x`, `y` for coordinates). As scope or complexity grows, switch to
  descriptive names.

- **Booleans**: name so they read naturally in conditionals
  (`is_valid`, `has_errors`, `is_complete`), not `flag`, `check`, `status`.

- **Avoid vague verbs**: do not name functions `handle_*`, `process_*`, `do_*`,
  or `manage_*` without further specificity — describe the actual action
  (`validate_user_input`, `merge_customer_records`).

- **No abbreviations** unless domain-standard (`id`, `url`, `html`). Spell out
  words (`number` not `num`, `configuration` not `config`, unless `config` is
  an established convention in this codebase).

- **Consistency**: once a term is chosen for a concept (e.g. `invoice` vs
  `bill`), use it consistently across the entire codebase.

**Note on PEP8 naming conventions**: follow PEP8's *casing* rules
(`snake_case` for functions/variables, `PascalCase` for classes,
`UPPER_SNAKE_CASE` for constants) — but apply the length/descriptiveness
principles above *within* those casing rules. PEP8 dictates the *form* of a
name; this standard dictates its *length and content*.

## 2. PEP8 — Style Guide for Python Code

Follow PEP8 for all formatting, layout, and style conventions: indentation,
line length, import ordering, whitespace, casing conventions, and so on.
Where PEP8 is silent or ambiguous, prefer the conventions already used
elsewhere in this codebase.

## 3. PEP257 — Docstring Conventions

All public modules, functions, classes, and methods must have docstrings
following PEP257: a one-line summary, followed by a blank line and more
detail if needed. Use triple double-quotes (`"""`). Docstrings should describe
*what* a function does and *why*, complementing (not duplicating) the
descriptive naming from section 1 — the name should make the *what* mostly
obvious; the docstring can add *why*, edge cases, and units/types where useful.

## 4. PEP20 — The Zen of Python

Apply the Zen of Python as a general design philosophy, especially:
- Explicit is better than implicit
- Simple is better than complex
- Readability counts
- There should be one — and preferably only one — obvious way to do it

When PEP20 principles and the naming standard (section 1) appear to conflict
— e.g. "simple is better than complex" vs. "use long descriptive names" —
resolve in favor of **readability for a human reviewer**, which is the shared
underlying goal of both.

## Precedence

If these standards ever conflict, resolve in this order: naming (1) >
PEP8 (2) > PEP257 (3) > PEP20 (4), but in practice conflicts should be rare
since all four ultimately serve readability.
