# Boltzmann Machine — Manifest

A network of binary switches connected by mutual attractions and repulsions that jitters randomly until it settles into its lowest-energy configurations — turning probability inference into thermal physics.

## First Principles (25%)

How can a machine store a *probability distribution* over patterns (not just a single rigid input-to-output function) and fill in missing pieces from any direction?

Statistical mechanics already solved this for magnets (the Ising model). Assign every binary state $`s \in \{0, 1\}^n`$ a scalar **energy** $`E(s) = -\frac{1}{2} s^\top W s - b^\top s`$, where symmetric weights $`W_{ij} = W_{ji}`$ encode whether switches $`i`$ and $`j`$ want to agree or disagree. Heat the system to temperature $`T \gt 0`$ and let each switch flip locally with probability $`\sigma\!\left(\frac{1}{T}(b_i + \sum_j W_{ij} s_j)\right)`$. Because every edge is symmetric, no local probability currents can circulate forever (detailed balance holds), and the network **must** relax to the unique equilibrium Boltzmann distribution:

```math
P(s) = \frac{1}{Z} e^{-E(s)/T}
```

Low-energy states become probable; high-energy states become rare.

## Brute Fact (25%)

- **Primitives:** visible units $`V`$ (data), hidden units $`H`$ (latent features), symmetric zero-diagonal weights $`W = W^\top`$, biases $`b`$, and temperature $`T`$.
- **Concrete run (`machine.py`):**
  - Computes the exact partition function $`Z = \sum_{s} e^{-E(s)/T}`$ and verifies $`\sum_s P(s) = 1`$.
  - Runs 25,000 asynchronous Gibbs sweeps on a 4-unit Ising network; the empirical histogram matches the exact analytical $`P(s)`$ within $`L_1`$ error $`\lt 0.04`$.
  - Trains a 2-visible, 1-hidden Restricted Boltzmann Machine (RBM) via 1-step Contrastive Divergence (`CD-1`) on even parity (`00`, `11`); probability mass concentrates to $`\gt 70\%`$ on valid even-parity states.
- **Hard boundary:** Computing $`Z`$ exactly requires summing all $`2^n`$ states ($`O(2^n)`$ — `#P`-hard in general). Beyond tiny $`n`$, training relies on MCMC/Gibbs sampling, which can get trapped in deep energy valleys (slow mixing) at low temperature.

## Abstraction (50%)

**Core lens — Computation as Sculpting an Energy Landscape:** Instead of writing an algorithm to generate or classify data, you shape a terrain $`E(s)`$ where **valid data sits in low valleys and nonsense sits on high hills**. Inference is just letting a noisy marble roll downhill and explore the valleys.

- **Learning has a strikingly simple physical law:** The gradient of log-likelihood with respect to weight $`W_{ij}`$ is:

  ```math
  \Delta W_{ij} \propto \langle s_i s_j \rangle_{\text{data}} - \langle s_i s_j \rangle_{\text{model}}
  ```

  - *Wake phase ($`\langle s_i s_j \rangle_{\text{data}}`$):* clamp the visible units to real data and push those valleys **down**.
  - *Sleep/dream phase ($`-\langle s_i s_j \rangle_{\text{model}}`$):* let the network hallucinate freely and push up any false valleys it falls into.
- **Why hidden units ($`H`$) matter:** Visible-only pairwise weights can only capture pairwise correlations. Adding hidden units introduces higher-order constraints (like XOR/parity), making Boltzmann machines **universal approximators of any discrete distribution** over $`\{0, 1\}^{|V|}`$.
- **Why symmetry ($`W = W^\top`$) is non-negotiable:** Symmetry guarantees that an explicit global energy $`E(s)`$ exists, so every unit works equally well as input or output — clamp *any* subset of bits and the rest infer the conditional distribution automatically.
- **Counterexample (what is *not* a Boltzmann machine):** A standard feedforward neural network. It maps $`x \to y`$ in one directed pass with no global energy function, cannot run backward to sample $`x`$ from $`y`$, and has no thermal equilibrium.
- **What you can predict:** Raising temperature $`T`$ flattens the landscape toward uniform noise (exploration); lowering $`T`$ freezes the system into its deepest ground states (combinatorial optimization / simulated annealing).

## Feynman Check

- **Without jargon:** A web of jittery binary switches where learning digs valleys under real patterns and fills in false valleys the web daydreams on its own.
- **Example vs. counterexample:** An RBM filling in missing pixels from either side (undirected energy model) vs. a feedforward classifier that only maps image $`\to`$ label.
- **What breaks it:** Computing the normalizing constant $`Z`$ explodes as $`2^n`$, and cold landscapes trap Gibbs samplers in a single valley so the "dream" phase stops seeing the rest of the terrain.
