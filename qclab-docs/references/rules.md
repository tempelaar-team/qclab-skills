# QC Lab Documentation Rules

The conventions QC Lab documentation follows, in the user guide (`docs/user_guide/`), the interactive documentation (`docs/interactive_docs/`), and docstrings and comments in QC Lab code. Each rule is a single numbered statement, so it can be cited, reviewed or contested individually ("per #55, …"). Each rule is checkable as written: a departure from it is a flag.

---

## 1. Capitalization

**1.** Capitalize a term when it names a QC Lab class, object or function; lowercase it for casual mention of the abstract concept.

**2.** Rule 1 also applies to compound forms that name a Task, Recipe or Ingredient by category ("update Task", "initialization Recipe", "collect Recipe", "hop Ingredient"), including when the compound refers to an attribute of the Algorithm or Model object.

**3.** Python identifiers in code (e.g. ``update_recipe``, ``initialization_recipe``) keep their snake_case form even when the prose form ("the update Recipe") is capitalized per #2.

## 2. Core objects

**4.** "Simulation object": capitalized.

**5.** "Model object": capitalized.

**6.** "Algorithm object": capitalized.

**7.** "Constants object": capitalized when referring to the QC Lab Constants class.

**8.** "Data object": capitalized.

**9.** "State object": capitalized.

**10.** "Parameters object": capitalized.

## 3. Dynamics Driver

**11.** "Dynamics Driver": both words capitalized when referring to the QC Lab component.

**12.** "Driver": capitalized when used as a short form of "Dynamics Driver".

## 4. Tasks, Ingredients, Recipes

**13.** "Task" (standalone noun): capitalized when referring to a QC Lab Task.

**14.** "Ingredient" (standalone noun): capitalized when referring to a QC Lab Ingredient.

**15.** "Recipe" (standalone noun): capitalized when referring to a QC Lab Recipe.

**16.** Task category compounds ("initialization Task", "update Task", "collect Task") are capitalized in body prose (per #2).

**17.** Recipe category compounds ("initialization Recipe", "update Recipe", "collect Recipe") are capitalized in body prose, including when describing the corresponding attribute of the Algorithm object (per #2).

**18.** An Ingredient returns a physically meaningful quantity, but not necessarily a single scalar or array: the sparse-gradient Ingredients return a tuple ``(inds, mels, shape)``, and the *ab initio* property calculator returns a dictionary. In overview prose, do not characterize Ingredients as returning "a single quantity"; describe the return shape only where it matters, and reference :ref:`Ingredients <ingredient>` for the full list of slot signatures.

## 5. *Ab initio* components

**19.** "Calculator": capitalized when referring to the dedicated Ingredient that wraps the electronic-structure software.

**20.** "Interface": capitalized when referring to a QC Lab Interface (e.g. the Q-Chem Interface).

## 6. Acronyms, packages and proper nouns

**21.** "QC Lab": two words, both capitalized, no italics.

**22.** Define "quantum–classical (QC) dynamics" on first use, then use "QC dynamics".

**23.** Package names use their exact canonical capitalization: NumPy, Numba, h5py, mpi4py, ASE.

**24.** "Python": always capitalized as a language name.

**25.** Italicize *ab initio* wherever typesetting permits (``*ab initio*`` in Markdown and `.rst`; ``\emph{ab initio}`` in LaTeX). Plain "ab initio" is acceptable in unstyled contexts such as code comments.

**26.** "TD-DFT": uppercase, hyphenated.

**27.** "Q-Chem": hyphen, capital Q and capital C.

**28.** "Multiprocessing module": capital M when naming the Python module; lowercase "multiprocessing" for the general concept.

**29.** Define "Message Passing Interface (MPI)" on first use, then use "MPI".

## 7. Names of Models, Algorithms and Interfaces

**30.** Infer how a Model, Algorithm or Interface is named, abbreviated and capitalized from the existing documentation and source, and apply that form consistently. When a new one is introduced, settle its form once (prose name, abbreviation and heading form), then follow it everywhere. Existing examples, which illustrate the pattern and are not a complete list:
- "the spin-boson model": lowercase in body prose, "Spin-Boson Model" in a section heading; the class is ``SpinBoson``.
- "Holstein lattice": "Holstein" capitalized as a proper noun, "lattice" lowercase; the classes are ``HolsteinLattice`` and ``HolsteinLatticeReciprocalSpace``.
- "fewest-switches surface hopping (FSSH)": defined on first use, then "FSSH"; "the FSSH algorithm", with "algorithm" lowercase; the classes are ``FewestSwitchesSurfaceHopping`` and ``FewestSwitchesSurfaceHoppingAbInitio``.
- "mean-field dynamics" / "mean-field algorithm": the primary name, introduced with "(also known as Ehrenfest dynamics)" on first use in a section that introduces the algorithm.

## 8. Component relationships

**31.** The Simulation object **contains** the Model and Algorithm objects (and the rest of the simulation information).

**32.** The Algorithm object **contains** a chronological list of Tasks.

**33.** The Model object **contains** a list of Ingredients.

**34.** A Recipe is **a chronological list of Tasks**.

**35.** Tasks **operate on** the State and Parameters objects to update their contents. (Refined by #36: State always, Parameters optionally.)

**36.** Tasks operate on the State object in every simulation, but on the Parameters object only when the Algorithm's Recipes populate it; the two are not symmetric. Do not describe them with identical verbs, and do not let a capability statement (#35) read as routine per-step behavior. The State object holds the trajectory-resolved variables that evolve; the Parameters object is an optional relay to the Model (#44), populated only when an Ingredient must depend on a quantity that changes during the simulation, and empty otherwise. Match a verb's modality to intent: capability ("can serve") versus routine ("serves").

**37.** Tasks **call** Ingredients; Ingredients are **supplied to** Tasks via the Model object.

**38.** Invocation verbs are fixed. Tasks and Recipes are *executed* (the Dynamics Driver or Algorithm executes a Recipe's Tasks; the code calls ``execute_recipe``); Ingredients are *called* (#37). Do not describe either as being "run".

**39.** Ingredients **generate** the physically relevant quantities of a Model.

**40.** The Dynamics Driver **accepts** the Simulation object as input.

**41.** The Dynamics Driver **executes** the simulation.

**42.** The Dynamics Driver **creates** the State and Parameters objects at the outset of the simulation.

**43.** The Dynamics Driver **returns** the Data object.

**44.** The Parameters object **relays** transient quantities to the Model object.

**45.** Tasks are the **building blocks** of an Algorithm.

**46.** Ingredients are the **building blocks** of a Model.

**47.** Recipes are **chronological**: their Tasks must be executed in consecutive order.

**48.** The Ingredients list is **unordered in principle**; the append-to-override pattern is a consequence of back-to-front lookup, not a property of the list ordering itself.

**49.** A simulation consists of **two coequal parts**, an Algorithm and a Model; the Dynamics Driver executes the simulation built from them.

**50.** Cross-compatibility between Algorithms and Models holds in general: any diabatic Algorithm shipped with QC Lab runs with any diabatic Model.

**51.** Cross-compatibility has an exception: *ab initio* Models pair **only** with *ab initio* Algorithms, and vice versa.

**52.** Analytical gradient and derivative Ingredients (e.g. ``dh_qc_dzc``) are **optional** Ingredients that **override** a Task's default numerical implementation.

**53.** Adding new physics means "adding necessary Tasks and Ingredients to the codebase, and then modifying the recipes and lists"; use this phrasing rather than implying that reordering existing pieces suffices.

**54.** Attribute behavior to the component responsible: whether the Parameters object is populated depends on the Algorithm (its Recipes), not on "the simulation"; output is averaged by the Data object, not by the Dynamics Driver, which only hands the output dictionary to it.

## 9. Time steps

**55.** Use "time step" (two words). Avoid bare "step" when the meaning is one iteration of the integrator forward in time.

**56.** The two granularities are the **"update time step"** and the **"collect time step"**, matching the ``dt_update`` and ``dt_collect`` settings.

**57.** Never write "collection time step"; always "collect time step".

**58.** Subdivisions of a time step (an RK4 sub-step, etc.) remain "sub-step" or "step" in context; #55 applies only to the integrator's iteration forward in time.

## 10. Hyphens and dashes

**59.** Prefer the en dash for compound proper nouns and paper-style phrases wherever typesetting allows; hyphens are acceptable in plain-text contexts such as code comments.

**60.** "quantum–classical": prefer the en dash in body prose.

**61.** "Fenna–Matthews–Olson": prefer en dashes.

**62.** "Runge–Kutta": prefer the en dash.

**63.** "spin-boson": hyphenated.

**64.** "fewest-switches surface hopping": hyphenated.

**65.** "mean-field": hyphenated.

**66.** "complex-valued classical coordinate": hyphenated (not "complex-classical coordinate").

**67.** "velocity Verlet": lowercase "v", capital "V".

**68.** Scientific abbreviations keep their exact form: TD-DFT, cc-pVDZ, ωB97X-D.

**69.** Composite words such as "back-to-front" and "on-the-fly" are hyphenated.

**70.** The en-dash preference does **not** apply inside math ``\mathrm{...}`` subscripts; ASCII hyphens are preferred there (e.g. ``\hat{H}_\mathrm{q-c}``).

**71.** Do not use a double hyphen ``--`` as a mid-sentence dash in prose; recast with a semicolon, colon or parenthesis, or an en dash where a true dash is wanted.

## 11. Terminology and word choice

**72.** The bare term "built-in" is ambiguous to users who don't yet know the distinction between shipped functionality and user-written extensions. On first use in a section, write "Ingredients shipped with QC Lab", "Algorithms shipped with QC Lab" (and similar), or describe the distinction explicitly. Later uses in the same section may use "shipped" or the bare noun.

**73.** Use "simulation" for the whole computation, and "batch" and "trajectory" for the sampling units; avoid the bare term "run", which has an ambiguous established meaning in the field.

**74.** The ``classical_coordinate_weight`` (``h``) is called "the weight" of the coordinate.

**75.** "diabatic basis" and "adiabatic basis": lowercase in body prose.

**76.** "real space", "reciprocal space" and "physical basis": lowercase in body prose.

**77.** Say "physical" explicitly when meaning physical positions and momenta. The bare terms "position" and "momentum" refer to the position and momentum coordinates $q$ and $p$ (from the real and imaginary parts of $z$), which coincide with the physical positions and momenta only in the physical basis.

## 12. Mathematical notation and indices

**78.** The Hamiltonian decomposition is $H(q, p) = \hat{H}_\mathrm{q} + \hat{H}_\mathrm{q\text{-}c}(q) + H_\mathrm{c}(q, p)$.

**79.** The **site basis** is indexed by $n$, $m$. Site-basis states include the two diabatic states of the spin-boson model, the lattice sites of the Holstein lattice and the chromophores of the FMO complex.

**80.** The **reciprocal-space basis** is indexed by $k$, $\kappa$, as in momentum-space formulations such as ``HolsteinLatticeReciprocalSpace``.

**81.** An **arbitrary diabatic basis** is indexed by $\zeta$. Use $\zeta$ for formulas written in a basis-agnostic way; the site basis ($\zeta = n$) and reciprocal-space basis ($\zeta = k$) are special cases obtained by unitary transformation.

**82.** The **adiabatic basis** (eigenstates of $\hat{H}_\mathrm{q}+\hat{H}_\mathrm{q\text{-}c}$) is indexed by $\alpha$, $\beta$, a separate family from $\zeta$ because the basis depends on the classical coordinate.

**83.** The **active surface** is indexed by $a$, picked out of the $\alpha$ family.

**84.** A **phonon branch or vibrational mode** is indexed by $\mu$.

**85.** An **arbitrary classical coordinate** is indexed by $\xi$.

**86.** Primes are the overflow mechanism: any index symbol can be primed ($\xi'$, $\xi''$, $n'$, …) when more indices are needed than the named set provides.

**87.** The complex-valued classical coordinate is $z_\xi = \sqrt{m_\xi h_\xi / 2}\,(q_\xi + i p_\xi / (m_\xi h_\xi))$.

**88.** The derivative coupling has two related forms, depending on the variable of differentiation. The real-coordinate form is $d^\xi_{\alpha\beta}(q) = \langle \alpha(q) \vert \frac{\partial}{\partial q_\xi} \vert \beta(q) \rangle$; the complex-coordinate form used by the QC Lab implementation is $d^\xi_{\alpha\beta}(z) = \langle \alpha(z) \vert \frac{\partial}{\partial z_\xi^*} \vert \beta(z) \rangle$. Both are valid; use whichever fits the context. In both, the indices follow #79–#85 and the derivative uses the explicit fraction form (#102).

**89.** Symbolizing the batch dimension is optional. When a section uses a symbol for it, use ``B``, define it once as ``sim.settings.batch_size`` in that section, and use it consistently. In a list of entries with shape annotations, mark any non-array entry (a scalar or a dictionary) as such, so an absent shape reads as intentional. Complements #101, which governs the batch dimension in equations.

## 13. Voice, audience and style

**90.** Address the audience as **"users"** or **"you"**; never "the reader" or "readers".

**91.** Refer to a documentation unit as a **"section"** in body prose; never "page".

**92.** The target audience is **users new to QC Lab**; users learning new features are the secondary audience.

**93.** In the user guide, avoid trivial or empty sentences, such as "Note that…", "This section is important…", "Of course,", "It is worth noting that…". The interactive documentation is exempt (#99).

**94.** Avoid unwarranted adjectives, such as "intentionally", "deliberately", "canonical", "natural", "highest-leverage".

**95.** Avoid framings that lock the count of QC Lab's building blocks, such as "three layers" for Ingredients, Tasks and Recipes, "three named concepts" or "three things"; users may count them differently. Describe each on its own terms.

**96.** Avoid strong generic design claims such as "a new algorithm = a new ordering of existing tasks" or "a new model = a new ingredient list": new Algorithms may require new Tasks, and new Models new Ingredients.

**97.** Mark a list as **comprehensive** or **representative** when the distinction is not obvious from context.

**98.** The Ingredient slot ``h_qc`` is called the **"quantum–classical interaction Hamiltonian"** in primary prose; "quantum–classical coupling Hamiltonian" is an acceptable synonym.

**99.** The interactive documentation is written in a casual, friendly voice for users meeting QC Lab for the first time. Conversational openers and short exclamations ("Sure!", "easy!", "straightforward!", "Let's try") are appropriate there and should not be stripped. All other rules apply there too; only #93 is relaxed.

**100.** When an analogy or metaphor introduces QC Lab's architecture, the QC Lab object names are the metaphor terms, without scare quotes, and follow #1. The analogy may be extended to spell out object relationships where this helps users (e.g. *the Simulation object is equipped with a Model object that provides Ingredients and an Algorithm object that provides the Recipe composed of Tasks*). Lowercase casual usage ("different models and algorithms can be swapped in and out") remains fine for the abstract concept.

**101.** Formulas are written per trajectory. The batch dimension is **not** an index in equations, even where the NumPy array has it as its leading dimension; the array layout is described separately, in code or in a shape note (e.g. "``(B, C, N, N)``" next to the formula).

**102.** Derivatives are written in the explicit fraction form, not with a subscripted $\partial$: $\frac{\partial}{\partial q_\xi}$ for a real coordinate, and $\frac{\partial}{\partial z_\xi^*}$ for the conjugate of a complex coordinate (matching the Ingredient slot name ``derivative_coupling_dzc``). The shorthand $\partial_\xi$ is ambiguous between the two and is not used. A formula with real-coordinate arguments ($|\alpha(q)\rangle$) differentiates with respect to $q$; one with complex-coordinate arguments ($|\alpha(z)\rangle$) with respect to $z^*$.

**103.** When describing when the initialization Recipe is executed, write **"before the dynamics start"**, not "at `t = 0`" or "when the time index is zero"; reserve the time-index framing for code-level explanations and docstrings.

**104.** In overview prose and module-map listings, prefer category names ("the *ab initio* Algorithms", "Algorithm subclasses", "Model subclasses") over enumerated class names, which belong in reference sections, compatibility tables and ``:class:`` cross-references.

**105.** Describe generic concepts at the level of generality QC Lab supports; do not scope a generic quantum–classical dynamics concept to whichever shipped Algorithm or Model an author happened to read.

**106.** Do not explain a core concept through niche or still-developing functionality (e.g. the *ab initio* path). Naming such a feature to *scope* a claim correctly is fine.

**107.** A claim of genericity must survive the diabatic/adiabatic distinction: the wavefunction entry is ``wf_db`` (diabatic) or ``wf_adb`` (adiabatic, as in *ab initio* simulations), so it can't be presented as universally ``wf_db``.

**108.** Illustrative examples should be legible without knowledge of a specific Algorithm's internal implementation.

**109.** Keep cross-link sentences brief and don't pre-explain the linked section: "See :ref:`State and Parameters Objects <state-and-parameters>` for details." rather than a summary of its contents.

**110.** A cross-reference should name *why* a user would follow it: not a bare "See X.", not a summary of the target's contents (#109), and not a mischaracterization of the target. Keep a section's worked content within its scope, and defer mechanics owned by another section to a cross-reference rather than duplicating them.

**111.** Before declaring a section finished, run ``sphinx-build -n`` (nitpicky) and resolve every missing-reference warning.

---

**Not yet covered.** No conventions exist yet for: backticks versus ``:func:``/``:class:`` cross-references, when to use code blocks, when to typeset equations, diagrams, heading depth, and cross-reference style. Don't flag these; propose a rule instead (see "Adding a rule" in SKILL.md).
