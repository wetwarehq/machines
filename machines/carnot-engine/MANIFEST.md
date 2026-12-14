# Carnot Engine — Manifest

An idealized four-stroke heat engine that proves you can never turn 100% of heat into work — and sets the exact speed limit that no physical engine, made of any material in the universe, can ever beat.

## First Principles (25%)

A waterfall generates power only because water falls from a high elevation to a low one; flat water at any height does zero work. Sadi Carnot realized in 1824 that **heat works the same way**: useful mechanical work requires heat flowing from a hot reservoir ($`T_H`$) down to a cold reservoir ($`T_C`$).

To waste zero opportunity along the way, every step must be **reversible** — no friction, and no heat jumping across a finite temperature gap (since heat flowing from hot to cold without pushing a piston throws away potential work). That forces exactly two kinds of strokes:
1. **Isothermal strokes** (touching a reservoir at the *same* temperature as the gas to absorb $`Q_H`$ or dump $`Q_C`$).
2. **Adiabatic strokes** (thermally sealed, expanding or compressing purely to slide the gas's temperature between $`T_H`$ and $`T_C`$ with zero heat transfer).

## Brute Fact (25%)

- **Primitives:** a working gas $`(P, V, T, S)`$ with heat-capacity ratio $`\gamma`$, two thermal baths $`0 \lt T_C \lt T_H`$, and the 4-stroke loop: isothermal expansion ($`T_H`$) $`\to`$ adiabatic expansion ($`T_H \to T_C`$) $`\to`$ isothermal compression ($`T_C`$) $`\to`$ adiabatic compression ($`T_C \to T_H`$).
- **Concrete run (`machine.py`):** Simulates the 4-stroke loop across both monatomic ($`\gamma = 5/3`$) and diatomic ($`\gamma = 7/5`$) ideal gases and verifies to $`\lt 10^{-12}`$:
  - Exact closed-loop state return ($`V_1' = V_1, P_1' = P_1, T_1' = T_1`$);
  - First Law: $`W_{\text{net}} = Q_H + Q_C`$ and $`\Delta U_{\text{cycle}} = 0`$;
  - Second Law: $`\Delta S_{\text{system}} = 0`$ and $`\Delta S_{\text{universe}} = 0`$;
  - Universal efficiency: $`\eta = W_{\text{net}} / Q_H = 1 - T_C / T_H`$, completely unchanged whether $`\gamma = 5/3`$ or $`\gamma = 7/5`$.
- **Hard boundary (`spec-only` tier):** Not a computing machine, and physically unreachable at nonzero power — true reversibility requires moving infinitely slowly (zero power output). Any real engine moving at finite speed generates entropy ($`\Delta S_{\text{univ}} \gt 0`$) and gets strictly less than $`1 - T_C/T_H`$.

## Abstraction (50%)

**Core lens — The Conservation Law of Entropy sets a Material-Independent Ceiling:** Why can't a clever engineer using exotic quantum fluids or super-alloys beat $`\eta = 1 - T_C / T_H`$?

Run Carnot's reductio ad absurdum: suppose Engine X beat a Carnot engine between the same $`T_H`$ and $`T_C`$. Couple Engine X to a Carnot engine **running in reverse** (as a heat pump). Together they would pump net heat uphill from cold to hot with zero external work — violating the Second Law. Therefore:
1. **Every reversible engine between $`T_H`$ and $`T_C`$ has the exact same efficiency** — working substance ($`\gamma`$, steam, helium, photons, rubber bands) cancels out completely.
2. **Entropy $`S`$ is the conserved currency of reversible heat flow:** absorbing $`Q_H`$ brings in entropy $`Q_H / T_H`$; since a closed cycle cannot accumulate entropy ($`\Delta S_{\text{sys}} = 0`$), you *must* dump at least the same entropy $`Q_H / T_H`$ into the cold bath, which costs heat $`|Q_C| = T_C (Q_H / T_H)`$. Whatever energy is left over is your maximum work:

   ```math
   W_{\max} = Q_H - |Q_C| = Q_H\left(1 - \frac{T_C}{T_H}\right)
   ```

- **What it subsumes:** Defines the **absolute Kelvin temperature scale** itself ($`T_C / T_H \equiv |Q_C| / Q_H`$), bounds every power plant, internal combustion engine, refrigerator, and heat pump, and underpins information thermodynamics (see `szilard-engine`).
- **Counterexample (what is *not* a Carnot engine):** An electrical battery or fuel cell converting chemical free energy directly to work at constant temperature is *not* bounded by $`1 - T_C/T_H`$ (it isn't a heat engine running on a thermal gradient). Conversely, an Otto/Diesel engine is a heat engine, so it *is* strictly bounded below $`1 - T_C/T_H`$.
- **What you can predict:** If a power plant runs steam at $`600\text{ K}`$ against a $`300\text{ K}`$ river, no engineering breakthrough short of raising $`T_H`$ or lowering $`T_C`$ can ever push thermal efficiency above $`50\%`$.

## Feynman Check

- **Without jargon:** You can only harvest work from heat by letting it fall from hot to cold, and because you must dump the incoming disorder into the cold side, at least the fraction $`T_C/T_H`$ of the heat is an unavoidable tax.
- **Example vs. counterexample:** Steam turbine ($`T_H=600\text{ K}, T_C=300\text{ K} \implies \eta \le 50\%`$) vs. a room-temperature fuel cell (not a heat engine, so Carnot's thermal bound doesn't apply).
- **What breaks it:** Running at finite speed introduces friction and temperature drops ($`\Delta S_{\text{univ}} \gt 0`$), dropping real efficiency below $`1 - T_C/T_H`$; hitting $`\eta = 1`$ requires $`T_C = 0\text{ K}`$ (unreachable by the Third Law).
