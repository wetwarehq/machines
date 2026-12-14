"""Formalization of the Schönfinkel-Curry SKI Combinator Machine (1924)."""

from __future__ import annotations

from dataclasses import dataclass

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="ski-combinator-machine",
    name="SKI Combinator Machine",
    year=1924,
    authors=("Moses Schönfinkel", "Haskell Curry"),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="Term-rewriting system over {S, K, I} with S x y z -> (x z)(y z) and K x y -> x",
    complexity_or_power="Turing-complete (stateless, variable-free combinatory logic)",
    faithfulness_boundary="Exact normal-order reduction up to finite memory and explicit step bound.",
    references=(
        "Schönfinkel (1924), Über die Bausteine der mathematischen Logik, Math. Ann. 92",
        "Curry & Feys (1958), Combinatory Logic Vol. I, North-Holland",
    ),
)


@dataclass(frozen=True)
class Sym:
    name: str


@dataclass(frozen=True)
class App:
    fn: Term
    arg: Term


Term = Sym | App

S = Sym("S")
K = Sym("K")
I = Sym("I")


def app(*terms: Term) -> Term:
    res = terms[0]
    for t in terms[1:]:
        res = App(res, t)
    return res


def step_normal_order(t: Term) -> tuple[Term, bool]:
    """Perform a single leftmost-outermost combinator reduction step."""
    # Check top-level redexes first
    if isinstance(t, App):
        if t.fn == I:
            return t.arg, True
        if isinstance(t.fn, App) and t.fn.fn == K:
            return t.fn.arg, True
        if (
            isinstance(t.fn, App)
            and isinstance(t.fn.fn, App)
            and t.fn.fn.fn == S
        ):
            x = t.fn.fn.arg
            y = t.fn.arg
            z = t.arg
            return App(App(x, z), App(y, z)), True
        # Otherwise reduce function part first, then argument
        new_fn, changed = step_normal_order(t.fn)
        if changed:
            return App(new_fn, t.arg), True
        new_arg, changed = step_normal_order(t.arg)
        if changed:
            return App(t.fn, new_arg), True
    return t, False


def normalize(t: Term, max_steps: int = 50_000) -> tuple[Term, int, bool]:
    cur = t
    for steps in range(max_steps):
        nxt, changed = step_normal_order(cur)
        if not changed:
            return cur, steps, True
        cur = nxt
    return cur, max_steps, False


def abstract(var: str, body: Term) -> Term:
    """Bracket abstraction [var] body -> pure SKI term without var."""
    if isinstance(body, Sym):
        if body.name == var:
            return App(App(S, K), K)  # I = S K K
        return App(K, body)
    return App(App(S, abstract(var, body.fn)), abstract(var, body.arg))


def church(n: int) -> Term:
    """Compile Church numeral n = lambda f. lambda x. f^n x into pure SKI."""
    f, x = Sym("f"), Sym("x")
    body: Term = x
    for _ in range(n):
        body = App(f, body)
    return abstract("f", abstract("x", body))


def church_to_int(term: Term) -> int:
    """Decode a Church numeral by applying it to symbolic successor 's' and 'z'."""
    s, z = Sym("s"), Sym("z")
    nf, _, ok = normalize(app(term, s, z))
    assert ok, "Church numeral did not normalize"
    count = 0
    cur = nf
    while isinstance(cur, App) and cur.fn == s:
        count += 1
        cur = cur.arg
    assert cur == z, f"Unexpected normal form tail: {cur}"
    return count


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: S K K x ->* x (I derived from S and K alone)
    x = Sym("x")
    nf, _, ok = normalize(app(S, K, K, x))
    assert ok and nf == x
    checks += 1

    # Witness 2: Church addition: ADD = \m.\n.\f.\x. m f (n f x)
    m, n, f, xv = Sym("m"), Sym("n"), Sym("f"), Sym("x")
    add_term = abstract("m", abstract("n", abstract("f", abstract("x", app(m, f, app(n, f, xv))))))
    assert church_to_int(app(add_term, church(2), church(3))) == 5
    checks += 1

    # Witness 3: Church multiplication: MUL = \m.\n.\f. m (n f)
    mul_term = abstract("m", abstract("n", abstract("f", app(m, app(n, f)))))
    assert church_to_int(app(mul_term, church(3), church(4))) == 12
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="S K K x = x; pure SKI Church arithmetic verified (2+3=5, 3*4=12)",
    )
