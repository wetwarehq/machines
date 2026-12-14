# Carnot Engine

- **Slug:** `carnot-engine`
- **Year:** 1824
- **Author:** Sadi Carnot
- **Category:** `thermodynamic`
- **Formalization Tier:** `spec-only`
- **Computability Power:** Physical thermodynamic idealization (not a model of computation); establishes the universal upper bound on heat-engine efficiency and the Second Law of Thermodynamics.

## Formal Definition

A Carnot Engine is a 4-stroke reversible thermodynamic state machine operating between a hot reservoir at absolute temperature $`T_H`$ and a cold reservoir at $`T_C`$ ($`0 \lt T_C \lt T_H`$):

```math
M = \langle (P, V, T, S), T_H, T_C, \gamma, \{1 \to 2 \to 3 \to 4 \to 1\} \rangle
```

1. **Stroke $`1 \to 2`$ (Isothermal expansion at $`T_H`$):** absorbs heat $`Q_H = n R T_H \ln(V_2 / V_1)`$, entropy change $`\Delta S_{12} = +Q_H / T_H`$.
2. **Stroke $`2 \to 3`$ (Adiabatic expansion $`T_H \to T_C`$):** $`Q_{23} = 0`$, $`T V^{\gamma - 1} = \text{const}`$, $`\Delta S_{23} = 0`$.
3. **Stroke $`3 \to 4`$ (Isothermal compression at $`T_C`$):** rejects heat $`|Q_C| = n R T_C \ln(V_3 / V_4)`$, $`\Delta S_{34} = -|Q_C| / T_C`$.
4. **Stroke $`4 \to 1`$ (Adiabatic compression $`T_C \to T_H`$):** $`Q_{41} = 0`$, closing the loop back to $`(P_1, V_1, T_H, S_1)`$.

**Carnot's Theorem:** For *any* reversible cycle between $`T_H`$ and $`T_C`$, the efficiency is strictly independent of the working substance and equals:

```math
\eta_{\text{Carnot}} = \frac{W_{\text{net}}}{Q_H} = 1 - \frac{T_C}{T_H}, \qquad \Delta S_{\text{cycle}} = \Delta S_{\text{universe}} = 0
```

## Faithfulness Boundary

`spec-only`: A physical thermodynamic idealization (infinitely slow quasi-static reversible heat engine), not a digital computing device. `machine.py` formalizes the exact 4-stroke ideal-gas state trajectory and verifies the analytical conservation laws ($`\Delta U = 0`$, $`\Delta S_{\text{cycle}} = 0`$, $`\eta = 1 - T_C/T_H`$).

## Executable Witness

`machine.py` runs the complete 4-stroke state machine across multiple $`(T_H, T_C, \gamma)`$ regimes and verifies:
1. Exact closed-loop state return ($`V_1' = V_1, P_1' = P_1, T_1' = T_1`$);
2. First Law energy conservation ($`W_{\text{net}} = Q_H + Q_C`$, $`\Delta U_{\text{cycle}} = 0`$);
3. Second Law reversibility ($`\Delta S_{\text{system}} = 0`$ and $`\Delta S_{\text{universe}} = 0`$);
4. Exact Carnot efficiency $`\eta = W_{\text{net}}/Q_H = 1 - T_C/T_H`$ across monatomic ($`\gamma = 5/3`$) and diatomic ($`\gamma = 7/5`$) gases.

## References

- S. Carnot, *Réflexions sur la puissance motrice du feu*, Bachelier, Paris (1824).
- E. Fermi, *Thermodynamics*, Dover (1937).
