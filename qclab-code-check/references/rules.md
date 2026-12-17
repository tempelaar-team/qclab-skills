# QC Lab Code Rules

The standards QC Lab code is expected to meet. Each rule is a bold statement, a short explanation and, where it can be checked, a *Flag when* cue. Rules apply only to the kinds of code they concern: a Dynamics Driver or Interface engages far fewer rules than a Model or Algorithm.

Rules 17–19 form the **Organization** category: they concern where code lives in the QC Lab package.

---

## Philosophy

**1. The Algorithm/Model split is strict.**
An Algorithm (the dynamics method) is applied to a Model (the physical system); neither bleeds into the other. An Algorithm carries no physics-specific assumptions; a Model carries no dynamics-method logic.
*Flag when:* a Model embeds algorithm-specific behavior, or an Algorithm hard-codes a Model's parameters, dimensions or structure.

**2. Compose, don't reimplement.**
Build from existing Tasks and Ingredients; add new ones only where the physics or method is genuinely new. Read each bespoke unit's **body**, not its name, and distinguish two dispositions against the shared library:
- **Redundant duplication** reimplements shared behavior with no added capability, either by *calling* shared functions with only trivial glue (a pure-composition wrapper: a few shared calls plus packing, indexing or reshaping, and no original operation) or by *inlining* operations a shared unit already performs. Recommend composing from the shared unit instead.
- **Backward-compatible generalization (a supersede)** is allowed only if it mirrors the **entirety** of the existing unit, altered solely by keyword arguments that replace previously hardcoded values and default to those values, so that called without keywords it *is* the native unit. Verify by **diff** against the native, not by a numerical test: a behavioral change, a reordered computation or a different arithmetic path fails, even when the output agrees to round-off. A supersede carries the supersede tag (see the naming reference) and states its intent in its docstring.

*Flag when:* redundant duplication of either form appears (Verdict); code is a monolith that doesn't decompose into the shared building blocks (Question); a supersede changes behavior, reorders, or takes a different arithmetic path from the native it claims to generalize (Verdict); a legitimate supersede is present (Question: surface it for maintainer blessing, noting whether it is marked and documented).

**3. Three Hamiltonians are the floor; everything else is optional acceleration.**
A Model must be fully usable from its quantum, classical and quantum–classical Hamiltonians alone. Analytical shortcuts (e.g. gradients) are optional Ingredients that override a numerical fallback. `model.get(slot)` returns `(None, False)` when a slot is absent, so calling an optional Ingredient via `model.get(slot)[0](...)` **without branching on the `has_it` boolean** both crashes on a three-Hamiltonian Model and skips the fallback. Unguarded access to one of the three Hamiltonians is fine. The *ab initio* family is the one exception: lacking a global diabatic basis, it also requires a derivative-coupling Ingredient.
*Flag when:* code calls an optional Ingredient without checking `has_it`, or a Model is not defined by its three Hamiltonians alone.

**4. Physical interpretation lives only in the Model.**
Tasks and Algorithms treat coordinates abstractly; whether a coordinate is real space or reciprocal space, or a physical position or momentum, is imposed solely inside the Model. Where an Algorithm needs physical positions or momenta, it obtains them through the shared functions of rule 5.
*Flag when:* a Task or Algorithm assumes a physical meaning for a coordinate.

**5. Algorithms are basis-agnostic in the complex-`z` framework.**
Operations are formulated in the complex coordinates `z` and are invariant to the coordinate weight `h` and, ideally, to unitary basis transforms of the classical coordinates. Physical positions and momenta are obtained basis-independently through the shared functions built on the physical conjugation matrix S: `functions.calc_z_physical_position_component`, `functions.calc_z_physical_momentum_component` and `functions.calc_z_physical_momentum_reversal`, with S set up in the initialization Recipe by the `initialize_physical_z_conj_matrix` Task and its prerequisite Tasks (as in the shipped MSMASH and LZSH initialization Recipes).
*Flag when:* a step assumes the physical basis. Distinguish two cases:
- **Rewritable** (Verdict): a basis-agnostic form exists. Examples: an integrator that uses `h` **as** the harmonic frequency (it should take `harmonic_frequency` separately); a step that treats `q` and `p` (from the real and imaginary parts of `z`) as the physical position and momentum, e.g. via `z_to_q`/`z_to_p`, or extracts `p` and rebuilds `z`, where a `z`-native operation or the S-based functions above apply.
- **Irreducible** (Question at most): the dependence is intrinsic to the method, e.g. a splitting integrator whose drift/kick structure *is* the method. Confirm intent, and ensure any invariance claim in the docstring excludes it. Never direct a contributor toward a rewrite known to be broken.

Static inspection flags the pattern; full weight and basis invariance (especially bath-mode mixing or intrinsically complex H) is established with invariance test harnesses.

**6. Algorithms are complex-Hamiltonian compatible.**
An Algorithm must work when the total quantum Hamiltonian is complex-Hermitian (complex eigenvectors), not only real-symmetric. This is the rationale behind rule 15.
*Flag when:* a step assumes a real Hamiltonian or real eigenvectors in a way that would fail for complex H. Full confidence comes from a complex-basis invariance test (transform a real H by a complex unitary, run, transform back, expect machine-precision recovery).

**7. Cross-compatibility is a forward-looking contract.**
Any diabatic Algorithm must work with any diabatic Model, present or future. The *ab initio* Algorithm/Model family is the one exception and pairs only with itself.
*Flag when:* code ties an Algorithm to a specific Model, or vice versa, in a way that would break an as-yet-unwritten counterpart.

---

## Structure

**8. Tasks and Ingredients are defined by reference, at module scope.**
A Task is a module-level function, wired into a Recipe by reference (directly or through `functools.partial`), never defined inside a class. An Ingredient is a module-level function or, for Ingredients specific to one Model (including the `_init_*` setup functions), a method of that Model, wired into the Model's `ingredients` list by reference.
*Flag when:* a Task is defined inside a class, or a Recipe or Ingredient list holds an inline lambda or nested function in place of a named unit.

**9. A bespoke unit must earn its existence.**
A unit (module-level function or Task) is warranted when it is reused, when it carries non-obvious logic a name usefully documents, or, for a Task, when it occupies its own Recipe slot because it is **separately scheduled** (it runs at a distinct point, e.g. a snapshot Task capturing pre-step values, or it feeds several later Tasks). A gratuitous one-off is not: trivial body, a single consumer that already holds its inputs, and no plausible reuse. Shortness alone is no fault: QC Lab ships 3–8-line Tasks freely (`update_t`, `copy_in_state`, `initialize_norm_factor`, `collect_*`) and splits integrators into short sub-step Tasks (`update_z_rk4_*`).
*Flag when (Verdict):* a gratuitous one-off could be inlined at its single call site. Do not flag a Task merely for being short.

**10. Nested helper functions are mildly discouraged.**
Prefer a module-level helper with plain argument names (`z`, `wf_db`, …), or write the code out at the call site. A nested helper is acceptable where it clearly aids readability, e.g. building a callable to pass on to a root finder (where `functools.partial` on a module-level function is the alternative).
*Flag when (Question):* a Task, Ingredient or function defines a nested helper function.

**11. Models.**
Subclass `Model`. `__init__` defines a `default_constants` dict, calls `super().__init__(...)` and sets the update flags. A class-level `ingredients` list maps slot names to callables and supplies at least the three Hamiltonians (`h_q`, `h_qc`, `h_c`); optional slots (e.g. `dh_qc_dzc`, `dh_c_dzc`, `init_classical`, `hop`) and `_init_*` setup functions follow. Reach for shared Ingredients first. The class docstring cites the reference publication.
*Flag when:* the three Hamiltonians are missing or incomplete; a bespoke Ingredient duplicates a shared one; the reference publication is absent from the docstring.

**12. Algorithms.**
Subclass `Algorithm`. `__init__` takes `settings=None`, assigns `default_settings` **inside** `__init__` (not as a bare class attribute) and calls `super().__init__(...)`. Expose exactly three Recipes (`initialization_recipe`, `update_recipe`, `collect_recipe`) as lists of Tasks. Compose from `qclab.tasks`, rebinding State entries with `functools.partial(task, *_name=...)` rather than writing new Tasks. The initialization Recipe samples the classical coordinates through the Model via `tasks.initialize_z`; it does not read `z` from `sim.initial_state`. The collect Recipe follows the shared pipeline (`update_*` writes to `state`, `collect_*` writes to `state["output_dict"]`, and the Data object averages via `norm_factor`).
*Flag when:* a Recipe is missing; logic that belongs in a reusable Task is inlined into the Algorithm; `default_settings` is a bare class attribute; `z` is read from `initial_state`; or a bespoke per-trajectory accumulator list stands in as the primary output.

**13. Initial conditions live in the State object, not in Algorithm settings.**
Which state is initially populated, the initial coordinates, the initial populations: these are user-defined in `sim.state` (the electronic initial condition is `sim.state["wf_db"]`, consumed via `initialize_variable_objects`, as in FSSH), never encoded as Algorithm settings.
*Flag when:* a `default_settings` entry carries a physical initial condition (e.g. an index naming the initially populated state) rather than algorithm behavior.

**14. Ingredient and Task signatures.**
An Ingredient is `f(model, parameters, **kwargs)` and returns its quantity (sparse gradients return the `(inds, mels, shape)` triple). A Task is `f(sim, state, parameters, ...)` and returns `(state, parameters)`, with typed `sim`/`state`/`parameters`, reading and writing *named* State and Parameters entries, each name exposed as its own **explicit, typed `*_name` keyword with a string default**.
*Flag when:* a signature or return shape departs from these; a Task hard-codes an entry name instead of exposing a `*_name` keyword; or entry names are read from a catch-all `**kwargs` via `kwargs.get("x_name", "x")` (an older form) rather than explicit `*_name` parameters.

**15. Complex-safe manipulations use the shared linear-algebra forms.**
Basis transforms, inner products and propagators over complex arrays go through the shared complex-safe helpers (`functions.transform_vec`, `functions.transform_mat` and the `*_name`-wired Tasks built on them) or are written conjugate-correctly.
*Flag when (Verdict):* a complex array is transformed, contracted or propagated with an **unconjugated transpose** where a conjugate transpose is required (e.g. `einsum("bi,bij->bj", wf, U)`, which is `Uᵀc` where a diabatic→adiabatic projection is `U†c`; or a propagator `U diag(·) Uᵀ` instead of `U diag(·) U†`), or a hand-rolled form duplicates a shared helper.
*Flag when (Question):* a `.real`/`.imag` truncation of a possibly complex quantity, or missing eigenvector gauge fixing where a continuous phase could matter.

**16. No mutation of simulation-level state to serve a per-call need.**
`sim.settings` and other simulation-level or global state must not be mutated during a simulation to work around a per-call requirement; use a scoped copy instead, e.g. `Simulation.execute_task_sub_batch` to execute a Task for a sub-batch of trajectories. Settings are simulation-level configuration, not per-step state.
*Flag when:* code assigns to `sim.settings.*` (or similar shared state) inside a Task or function to change behavior mid-simulation, even if it restores the value afterward.

---

## Organization

**17. Shared Tasks live in `qclab/tasks/`, by kind.**
Initialization Tasks live in `initialization_tasks.py`, update Tasks in `update_tasks.py`, collect Tasks in `collect_tasks.py`.
*Flag when:* a Task is defined outside these modules, or in the module for a different kind.

**18. Shared Ingredients live in `qclab/ingredients.py`; shared helper functions in `qclab/functions.py`.**
An Ingredient is a function written to fill a slot in a Model's `ingredients` list, including optional ones a Model may register (e.g. `physical_momentum_reversal_numerical`). A numerical fallback that a Task calls directly when an optional Ingredient is absent (e.g. `functions.numerical_fssh_hop`, `functions.calc_z_physical_momentum_reversal`) is a helper function.
*Flag when:* a module-level Ingredient or helper function is defined elsewhere, e.g. in a Model or Algorithm module.

**19. Models and Algorithms live in their subpackages, one class family per module.**
Models live in `qclab/models/`, Algorithms in `qclab/algorithms/`, Dynamics Drivers in `qclab/dynamics/`, Interfaces in `qclab/interfaces/`. A Model or Algorithm module holds only its class and closely related variants (e.g. `FewestSwitchesSurfaceHopping` with `FewestSwitchesSurfaceHoppingAbInitio`; `HolsteinLattice` with `HolsteinLatticeReciprocalSpace`), is named after its class in snake_case, and its classes are imported in the subpackage's `__init__.py`.
*Flag when:* a Model or Algorithm module holds unrelated classes or module-level functions; or a class is missing from its subpackage's `__init__.py`.

---

## Naming

The naming reference (compounding hierarchy and vocabulary examples) is at the end of this file.

**20. The underscore is load-bearing, not decorative.**
In the namespaces QC Lab controls (State and Parameters keys, Ingredient slots), a leading underscore triggers framework behavior: an underscored State entry is held out of batch promotion; a setup slot named `_init_*` is run at initialization.
*Flag when:* an underscore is added to or dropped from these names casually; the failure is silent.

**21. Callable names mirror their slot.**
A per-Model setup function or bespoke Ingredient is named for the slot it fills (`_init_model` fills `"_init_model"`).
*Flag when:* a callable's name and its registered slot diverge.

**22. Slot-filling Ingredients read as `<slot>_<descriptor>`.**
Slot first, then the physical form (`h_c_harmonic`, `hop_harmonic`).
*Flag when:* a slot-filling Ingredient's name doesn't identify its slot, or the descriptor is vague about the physics.

**23. Names compound general-to-specific.**
Identifiers follow the compounding hierarchy: verb, core quantity, basis, variant discriminator, implementation tag, index. The core-quantity token is the **actual State entry** the unit reads or writes (`wf_db`, `dm_db`, `act_surf_ind`), not a vague physical category (`electronic`, `nuclear`).
*Flag when:* a name's parts are ordered against the hierarchy (e.g. basis or method before the quantity), or the quantity token names a physics concept rather than a State entry.

**24. A name describes the unit's operation, not a caller's parameterization.**
Don't bake a caller's usage into a name: a fraction, a step size or a convention the unit does not itself enforce (e.g. naming a unit for the half-step one caller passes, when it takes any step size), or a scheme the unit no longer implements.
*Flag when:* a name states a caller's parameter value or a superseded scheme.

**25. Abbreviations follow existing usage.**
QC Lab has a settled vocabulary of abbreviations; infer it from the existing source and documentation, and reuse a term where one exists rather than spelling it out or coining a synonym. When a genuinely new term is introduced, form it the way QC Lab forms names and fit it to the hierarchy; settle its form once, then use it consistently. The examples at the end of this file illustrate the pattern; they are not a complete list.
*Flag when:* code reinvents an existing term, or coins one that breaks the formation pattern. Surface a genuinely new term for maintainer review rather than rejecting it.

**26. Internal variable names reuse the vocabulary and stand on their own.**
Spell locals out descriptively and reuse QC Lab's established names (`wf_db`, `resc_dir_z`, `hop_ind`, `hop_dest`, …); keep short names only for genuine conventions: coordinates (`z`, `q`, `p`, `m`, `h`), the time step (`dt`), an index (`idx`), RK4 stages (`k1`–`k4`). A name must not read as a prominent physical concept in the file while denoting something unrelated. Correspondence to an origin code (the reference implementation a contribution was ported from) is **not** a naming justification.
*Flag when:* cryptic one-to-three-character locals appear outside the conventional set; a local deviates from an established QC Lab term; a name collides with a dominant domain term in the surrounding code; or a name is justified by matching an origin code.

**27. A unit whose operation is generic reads algorithm-neutrally.**
When a unit's operation is a plausible reuse candidate for other Algorithms (an array-level diagonalization, a force evaluation, a gauge fix, an integrator sub-step), its name and docstring describe *what it does*: the name carries quantity and operation tokens, not a role tag meaningful only inside one Algorithm, and the docstring leads with the operation, with any Algorithm-specific rationale as a trailing note. A unit decidedly tied to its Algorithm (its central, method-specific step) is legitimately named and described in that Algorithm's terms.
*Flag when (Question):* a generic-operation unit embeds an Algorithm-only role tag in its name, or its docstring describes the operation only through one Algorithm's use of it.

**28. Match QC Lab's house style, read from the codebase.**
Code follows the conventions observed in the surrounding QC Lab code, even where a widely used external convention would say otherwise; where the codebase is uniform, that uniformity is the standard.
*Flag when (Question):* code imports a convention foreign to QC Lab, one that marks a distinction QC Lab does not, where the house style is uniform. Confirm against the codebase.

---

## Docstrings and comments

**29. Every unit is documented.**
Each Model, Algorithm, Task and Ingredient carries a docstring.
*Flag when:* one lacks a docstring.

**30. Module and class docstrings are single lines.**
A module opens with a one-line docstring (`"""This module contains the <ClassName> algorithm class."""`, adjusted for the kind). A Model or Algorithm class docstring is a one-line name (e.g. `Mean-field dynamics algorithm class.`), optionally followed by a short attribution or citation block where credit is load-bearing; never a multi-paragraph description of the method, whose content belongs in the unit-level docstrings. (`MeanField` and `FewestSwitchesSurfaceHopping` each have a one-line class docstring.)
*Flag when:* a module docstring is absent or runs to several paragraphs, or a class docstring runs to several descriptive paragraphs.

**31. Docstrings use NumPy-style underlined sections, in the expanded triple-quote form.**
Section headers such as `Optional Keyword Arguments`, `Constants and Settings`, `Ingredients`, `Reads`, `Writes` and `Notes` are underlined with dashes; the reST `.. rubric::` style is not sanctioned. The opening and closing `"""` each sit alone on their own line.
*Flag when:* a docstring uses `.. rubric::` or another format, or opens with text on the `"""` line, or closes on the last text line.

**32. Docstrings state the quantity, its assumptions, its inputs and outputs, and its equation where one is central.**
An Ingredient names the physical quantity it computes; a Task states what it does. Both state the assumptions they rely on. Both document their inputs (keyword arguments, and the Model constants or Ingredients they depend on) and outputs, with dtype and shape. A Task's docstring is a one-line summary followed by: `Optional Keyword Arguments` (every `*_name` keyword), `Reads` and `Writes` (each State entry, with dtype and shape), `Notes` (defining the shape symbols, e.g. `B = batch_size`, `C = num_classical_coordinates`, `N = num_quantum_states`), plus `Constants and Settings` where it reads `sim.settings` or `sim.model.constants`, and `Ingredients` where it calls Model Ingredients. A unit implementing a **central defining formula** states it via `.. math::` or `:math:` (as for `update_derivative_coupling_dzc`, `update_wf_adb_hop_prob` and the Hamiltonian Ingredients); a standard numerical operation carries none (`update_wf_db_propagator`, `update_q_velocity_verlet`); a supersede mirrors its native's choice; when borderline, omit it. A supersede states its backward-compatible intent here.
*Flag when:* a docstring omits inputs, outputs, shapes, or (for Tasks) reads and writes; a Task omits `Optional Keyword Arguments`, or omits `Constants and Settings` or `Ingredients` while using them; a central-formula unit states its formula only in prose or not at all; or the stated purpose doesn't match the code.

**33. Comments are sparse and explain the non-obvious.**
Comments are standalone lines *above* the code they describe, not inline at end of line, written as capitalized, period-terminated sentences. Block boundaries use `# Begin <x>.` / `# End <x>.` markers, not dashed banners. A terse description of a non-obvious step is compliant; restating what a well-named line already says is not.
*Flag when:* comments annotate each Recipe entry; are lowercase fragments; use dashed banners; densely narrate self-evident lines; or leave genuinely non-obvious logic unexplained.

---

## Style

**34. Follow the PEP 8 baseline the code keeps.**
Four-space indentation, `snake_case` for functions and variables, `PascalCase` for classes, double-quoted strings.
*Flag when:* code departs from these.

**35. Class names are spelled out in full.**
Class names don't use the abbreviation vocabulary: `FewestSwitchesSurfaceHopping`, not `FSSH`.
*Flag when:* a class name is abbreviated.

**36. Type-hint the signatures of Tasks, Ingredients and other framework units; no return annotations.**
The arguments of a Task, Ingredient, Model method or Interface method carry type hints (the typed `sim`/`state`/`parameters` and typed `*_name` parameters). Hints on locals and plain module-level helpers are optional. The codebase uses no return annotations.
*Flag when:* such a unit's signature is unannotated; hints are demanded on a plain helper; a return annotation is demanded; or a return annotation is present (a minor inconsistency).

**37. Imports follow the namespaced convention.**
Shared access is namespaced (`from qclab import tasks, functions`; `from qclab.algorithm import Algorithm`; `from qclab import Simulation`).
*Flag when:* shared units are imported by bare name, or a file manipulates `sys.path` or guards imports with a `try/except ModuleNotFoundError` development-path workaround.

**38. Match the formatting of surrounding code: Black at its defaults.**
Lines stay within 88 columns (docstring math and tables may run longer); a multi-line `partial(...)` has one argument per line. Running Black satisfies most of this. Black does not rewrap docstrings or comments, so check those by hand, counting characters rather than bytes (non-ASCII names such as "Jíra" take one column each).
*Flag when:* formatting doesn't survive a Black pass, a docstring or comment line exceeds 88 characters (other than math or tables), or formatting is visibly out of step with the file.

---

## Naming reference

### Compounding hierarchy

Names are built left to right, general to specific:

```
[verb] → [core quantity] → [basis] → [variant discriminator] → [impl tag] → [index]
```

- **verb** (Tasks only): `update_`, `initialize_`, `collect_`, `calc_`, `diagonalize_`, `add_`
- **core quantity**: the actual State entry, formed either as a math-symbol transcription (base symbol, then subscripts, mirroring the equation: `h_q`, `h_qc`, `dh_qc_dzc`, `wf_db`) or as an adjective–noun phrase (`classical_force`, `quantum_energy`, `harmonic_frequency`)
- **basis**, if not already in the quantity: `db` / `adb`
- **variant discriminator**: the method, Algorithm or source distinguishing two units that compute the same quantity: `_rk4`, `_velocity_verlet`, `_fssh`, `_wf`, `_act_surf`
- **impl tag**: a trailing `_jit` for a Numba-compiled twin
- **index**: RK4 sub-steps last: `_k123`, `_k4`, `_sum`

Examples: `update_wf_db_rk4`, `update_dm_db_fssh`, `update_quantum_energy_act_surf`, `update_z_rk4_k123`, `dh_c_dzc_harmonic_jit`.

**Supersede tag.** A Task that is a backward-compatible superset of a shared Task (rule 2), not merged into it, is named `<native_task>_super_<algo>`: the native stem intact, `_super` marking the role, `_<algo>` naming the Algorithm it comes from. This keeps the lineage explicit, avoids a clash with the shared Task, and claims no merge. `super` is a role tag surfaced for maintainer blessing.
*Flag when:* a superset Task shadows the native name with no marker, or coins a name that forks the vocabulary.

### Vocabulary examples

A few established abbreviations, illustrating the pattern of rule 25; existing usage in the source and documentation is the reference.

| Abbr. | Meaning |
|---|---|
| `z` | complex-valued classical coordinate |
| `q`, `p` | position and momentum coordinates (from the real and imaginary parts of `z`); physical positions and momenta only in the physical basis. `q` is overloaded: "quantum" as a Hamiltonian subscript (`h_q`, `h_qc`) |
| `h` | Hamiltonian in `h_*`; also the classical-coordinate weight in the `z`-formalism math |
| `c`, `qc` | classical, quantum–classical (subsystem) |
| `dh`, `dzc` | derivative of a Hamiltonian; derivative with respect to the conjugate of `z` |
| `wf`, `dm` | wavefunction, density matrix |
| `db`, `adb` | diabatic, adiabatic (basis) |
| `act_surf` | active surface |
| `fssh` | fewest-switches surface hopping |
| `num` | number of |
| `eigvals`, `eigvecs` | eigenvalues, eigenvectors |
| `resc_dir_z` | momentum-rescaling direction (`z`-native) |
