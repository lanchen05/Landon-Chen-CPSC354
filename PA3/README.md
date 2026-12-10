# Assignment 3 – A Small Lazy Functional Language

An interpreter for a small functional programming language built on the λ-calculus, with arithmetic, conditionals, `let`/`letrec`, a fixed-point combinator, lists, and top-level sequencing. The syntax is loosely inspired by OCaml.

## Files

| File | Purpose |
|---|---|
| `grammar.lark` | Lark grammar (LALR), disambiguated with precedence levels |
| `interpreter.py` | Parser → AST transformer, `evaluate`, `substitute`, `linearize`, and the CLI |
| `interpreter_test.py` | Unit tests for parsing, substitution, evaluation, and interpretation |
| `test.lc` | Example program (factorial, Fibonacci, insertion sort) |

## Setup

macOS/Homebrew Python blocks system-wide `pip install`, so use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install lark colorama
```

(Or use `source setup.sh` from the template.) Run `source .venv/bin/activate` in each new terminal.

## Usage

Pass an expression or a `.lc` file path:

```bash
python interpreter.py "(\x.x + 1) 5"
# 6.0

python interpreter.py test.lc
# 120.0 ;; 55.0 ;; (1.0 : (3.0 : (3.0 : (4.0 : (5.0 : #)))))
```

Run the unit tests:

```bash
python interpreter_test.py
```

## Language

```
\x. e                    lambda
e1 e2                    application
e1 + e2, e1 - e2, e1 * e2, -e
e1 <= e2, e1 == e2       comparisons (1.0 = true, 0.0 = false)
if c then e1 else e2
let x = e1 in e2
letrec f = e1 in e2
fix e
#                        empty list (nil)
e1 : e2                  cons (right-associative)
hd e, tl e               head / tail
e1 ;; e2                 sequencing (top level only)
// comment, /* block comment */
```

### Precedence (lowest → highest)

1. `;;` (top level only)
2. `\x.`, `let`, `letrec`, `if` (extend as far right as possible)
3. `<=`, `==`
4. `+`, `-` (left-associative)
5. `*` (left-associative)
6. unary `-`, `fix`, `hd`, `tl`
7. application (left-associative)
8. `:` (right-associative)
9. names, numbers, `#`, parentheses

Because `:` binds tighter than application and `hd`/`tl`, `hd 1:2:#` parses as `hd (1:2:#)`.

## Evaluation

The interpreter is **lazy (call-by-name)**: it does not reduce under a lambda, and arguments are substituted unevaluated.

| Construct | Rule |
|---|---|
| β-reduction | `(\x.e) a --> e[a/x]` (capture-avoiding, fresh names `Var1`, `Var2`, …) |
| `let` | `let x = e1 in e2 --> (\x.e2) e1` |
| `letrec` | `letrec f = e1 in e2 --> let f = fix (\f.e1) in e2` |
| `fix` | `fix F --> F (fix F)` |
| `if` | `if 0 then A else B --> B`, any nonzero → `A` |
| `hd` / `tl` | `hd (a:b) --> a`, `tl (a:b) --> b` |
| `==` | structural equality on evaluated terms (works on lists) |

Arithmetic on non-numbers stays as an unevaluated term, e.g. `x + 1` evaluates to `(x + 1.0)`.

## Testing

All sample cases from the assignment spec (Parts 1–3 and `test.lc`) pass. They can be checked with `testing4b.py` using `testing-data.txt`.
