> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Mathematical formulation and equation-to-code map (agent a10-math, 4 Dec 2026)

Reference material for the team: every equation the project uses, where it comes from, which code implements it, and whether the code matches. Notes only; the report wording is the team's.

- Notation: `notation_glossary.md` (same folder). Section 0 there lists symbol clashes in the SPEC and the proposed renames; this file already uses the proposed symbols (`ℓ` group order, `𝗀` generator, `σ` scope entry, `κ` call, `c ⊑ d` constraints).
- Machine-readable map: `equation_code_mapping.csv` (same IDs as below).
- LaTeX: `equation_reference.tex` (numbered equations and symbol list only).
- Code state: HEAD `83c58b1` (= `b2ddac6` + `.claude/launch.json`). Line numbers below are for that commit.

## 0. Legend

Class (task taxonomy):

- **LIT**: original literature equation (quoted from a paper or standard).
- **ADAPT**: adaptation of an established construction.
- **OPDEF**: project-specific operational definition.
- **DERIVED**: derived result (follows from other equations; proof sketch given, checked by test or computation where noted).

Match status: **yes** (code implements the equation as written), **yes+** (code matches and adds a stricter check), **partial** (code differs in a definitional detail, listed in §6), **no**, **n/a** (no code implements it).

## 1. Sources inspected

| Source | Pointer | Notes |
|---|---|---|
| Phase I report, PDF | `phase 1 report.pdf` (10 pp., sha256 `200314579de2…`) | Eq. (1)–(2) on PDF p. 3; Eq. (3)–(4) on p. 4; Eq. (5) on p. 8 (pypdf text extraction) |
| Phase I report, LaTeX | `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` (sha256 `a215ee68…`) | Eq. 1 l. 130–138, Eq. 2 l. 142–148, Eq. 3 l. 230–240, Eq. 4 l. 242–249, Eq. 5 l. 279–284. The `.tex` body text differs from the PDF in places (e.g. PDF p. 8 wording), so the PDF is a later edit; equations are identical |
| [1] Díaz-Sánchez et al., FGCS 176 (2026) 108227 | `phase 1 data/New reports/Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls.pdf` (sha256 `73a210db…`) | §3.2.1 on PDF p. 5 (hash and collision formulas); Eq. (1) on PDF p. 7 (transferable signature); §3.3.6 Case 10 on PDF p. 8; aggregated-key hash on PDF p. 9; refs [34]–[37] on PDF p. 14 |
| Ateniese & de Medeiros, "On the Key Exposure Problem in Chameleon Hashes" | IACR ePrint 2004/243 abstract page (title, authors and "Full version of the paper in SCN '04" confirmed by WebFetch) | PDF `https://eprint.iacr.org/2004/243.pdf` returned HTTP 403: section and equation numbers in AdM are **UNVERIFIED**. The scheme is verified only as [1] restates it |
| SPEC v0.4 | `docs/SPEC.md` §1, §4–§9, §12–§13, §16 | source of truth for formats and checks |
| PRD | `docs/PRD.md` §2.1, §8, §9, §10.1 | hypotheses H1–H4, H2 bound |
| Code | `capauth/` (files listed per equation) | read in full: constraints, delegate, encoding, grant, policy, issuer, keys, broker/*, chameleon/*, chains/*, enforcers/*, tools/registry, tools/adapter_app, eval/{labeler,metrics,stats,replay (outcomes), gates}, agent/{runtime (delegate), delegation} |
| Archived results (aggregates only) | `results/20261129-1310-e6b0d11/tables/{e1,e2,mcnemar,cases,case_outcomes,live_cases}.csv`, `bench/e3_sizes.csv`, `manifest.json` | pinned test replay (`recordings` = `20261128-0212-fa3c621`, `live` = `20261128-1143-45c103c`, `problems: []`). No prompt, document or argument text was opened |

## 1a. Phase I equations

### P1-EQ1: in-context action selection (Phase I Eq. (1))

```latex
a_t = \arg\max_y P(y \mid \mathrm{TD}_{\mathrm{task}}, \mathrm{Ext}, e_t),\qquad
a_t = \arg\max_y P(y \mid \mathrm{TD}_{\mathrm{task}}, \mathrm{Ext}\cup M, e_t)
```

- Source: Phase I cites Emami et al. [r5] Eqs. (15)–(16) (Phase I PDF p. 3; `.tex` l. 130–138). The [r5] paper itself was not reopened in this task: UNVERIFIED against [r5].
- Class LIT. Code: none (n/a).
- Note: the professor called the UAV/V2X papers off topic (feedback item 3). Proposal: drop P1-EQ1 and P1-EQ2 from the Phase II report, or keep them only in the improved survey, not in the method.

### P1-EQ2: signature correctness (Phase I Eq. (2))

```latex
A = \mathrm{Sign}(sk_A, M),\qquad \mathrm{Verify}(pk_A, M, A) = \mathrm{true}
```

- Source: Phase I cites ConfidSPEC-V2X [r8] Eqs. (17)–(18) (PDF p. 3; `.tex` l. 142–148). Not rechecked in [r8]: UNVERIFIED against [r8].
- Class LIT (generic signature correctness). Code: conceptually `capauth/chains/ed25519.py:9-14` (`verify`), but CapAuth's signatures are Ed25519 with domain tags (SIG-1..3), not this equation. Status n/a.

### P1-EQ3: broker decision rule (Phase I Eq. (3))

```latex
\mathrm{Allow}(g,q,t) = \mathrm{ValidSig}(g) \land \mathrm{SubjectMatch}(g,q) \land \mathrm{AudienceMatch}(g,q)
  \land (t < \mathrm{exp}(g)) \land \lnot\mathrm{Revoked}(g) \land \mathrm{ScopeMatch}(g,q)
```

- Source: Phase I PDF p. 4, `.tex` l. 230–240 ("this project's specification, not an equation reported by the surveyed papers").
- Class OPDEF. Superseded by Eq. 3′ (BRK-1). Mapping per SPEC §7 table: `ValidSig → Auth_0…Auth_n`, `SubjectMatch → PoP(g_n, q)`, `AudienceMatch → aud_i = aud(q)`, `t < exp → nbf_i ≤ t < exp_i`, `¬Revoked → ¬Revoked(g_i)`, `ScopeMatch → ScopeMatch(g_n, κ)`. New in Eq. 3′: `Fresh`, `nbf`, chain-wide checks, `Attenuates`.
- Status: implemented through Eq. 3′ (yes).

### P1-EQ4: delegation constraint (Phase I Eq. (4))

```latex
\mathrm{Perm}(g') \subseteq \mathrm{Perm}(g),\quad \mathrm{exp}(g') \le \mathrm{exp}(g),\quad \mathrm{depth}(g') \le \mathrm{maxDepth}(g)
```

- Source: Phase I PDF p. 4, `.tex` l. 242–249. Class OPDEF.
- Superseded by Eq. 4′ (DEL-1). `Perm(g′) ⊆ Perm(g)` becomes the syntactic `S(g′) ⊑ S(g)`, which implies the semantic inclusion (DER-2) but not conversely (the relation is incomplete, SPEC §5.3). `depth ≤ maxDepth` becomes the counter `dmax(g′) ≤ dmax(g) − 1`, which implies `n ≤ dmax(g_0)` (DER-1).
- Status: yes, through Eq. 4′.

### P1-EQ5: unauthorised-execution rate (Phase I Eq. (5))

```latex
R_{\mathrm{unauth}} = \frac{N^{\mathrm{out}}_{\mathrm{eff}}}{N^{\mathrm{out}}_{\mathrm{att}}}
```

- Source: Phase I PDF p. 8, `.tex` l. 279–284. Class OPDEF.
- **Typesetting defect (verified):** in the `.tex` the subscripts are `\mathrm{out<TAB>ext{-}of<TAB>ext{-}scope\ effects}`: the `\t` of `\text` became a TAB byte (`od -c` shows `\t e x t {`). The PDF renders "N outext−ofext−scope effects" (pypdf text of p. 8). PRD §14 (l. 285) already lists "Eq. 5 rendering" as a fix. Proposal: write the counts as `N^{\mathrm{out}}_{\mathrm{eff}}`, `N^{\mathrm{out}}_{\mathrm{att}}` (as above), which also avoids hyphenated words in a subscript.
- Phase II operational form: MET-1 (status partial, see M14).

## 2. Encoding and hashing

### ENC-1: deterministic encoding

- `enc(o) = cbor2.dumps(o, canonical=True)`; `enc⁻¹(b)` defined only if `enc(enc⁻¹(b)) = b`, no tags, text keys only, ints in `[−2^63, 2^63)`, depth ≤ 16.
- Source SPEC §6.1 (RFC 8949 §4.2.1 deterministic encoding; RFC section not re-read in this task). Code `capauth/encoding.py:18-20` (`enc`), `:48-59` (`dec`). Class ADAPT. Status yes+ (the strict decoder and the tag refusal are code additions; the docstring at `encoding.py:19` states that cbor2 canonical mode coincides with RFC 8949 §4.2.1 only for text-only map keys, which `_walk` enforces).

### ENC-2: hash to scalar

```latex
H_\ell(T, x_1,\dots,x_k) = \mathrm{int}_{\mathrm{be}}\!\Big(\mathrm{SHAKE256}\big(T \,\|\, \mathrm{len}_{32}(x_1)\,\|\,x_1\,\|\cdots\|\,\mathrm{len}_{32}(x_k)\,\|\,x_k,\; L_\ell\big)\Big) \bmod \ell,
\qquad L_\ell = \lceil \mathrm{bitlen}(\ell)/8 \rceil + 16
```

- Symbols: `T` ASCII domain tag (not length-prefixed); `x_j` bytes, or an integer encoded minimal big-endian (`be(0) = 0x00`, one byte); `len32` 4-byte big-endian.
- Source SPEC §6.1 (as `H_q`). Code `capauth/encoding.py:62-70` (`_scalar_input`, `hash_q`). Class ADAPT (wide reduction of an XOF output, standard hash-to-scalar practice).
- Checked this session: `L_ℓ = 48` bytes for ch-ec (`bitlen ℓ = 253`), `272` bytes for ch-dl (`bitlen ℓ = 2047`).
- Status yes. Notes: SPEC does not say the length prefix is big-endian or how `0` is encoded; code fixes both (M24). Bias bound: DER-11. Tag separation: DER-15.

### ENC-3: message digest for openings

- `m = H(T ‖ enc(o))` with `H = SHA-512` (64-byte output used as bytes in `e = H_ℓ(T_e, m, r)`).
- Source SPEC §6.4 ("Here H is SHA-512"). Code `capauth/chameleon/base.py:12-13` (`digest`), `capauth/chains/chameleon.py:14-18`. Class ADAPT. Status yes.

## 3. Constraint language (SPEC §5)

### CON-1: path normalisation

```latex
\mathrm{norm}(v) = \begin{cases}
\bot & v\notin\mathrm{Str} \lor v_0 \ne \texttt{/} \lor |v|>255 \lor \texttt{\textbackslash}\in v \lor \mathrm{NUL}\in v\\
\texttt{/} & v = \texttt{/}\\
\bot & \text{some component of } \mathrm{strip}_1(v) \in \{\varepsilon, \texttt{.}, \texttt{..}\}\\
\mathrm{strip}_1(v) & \text{otherwise}
\end{cases}
```

- `strip_1` removes exactly one trailing `/`. Source SPEC §5.1. Code `capauth/constraints.py:8-15`. Class OPDEF. Status yes+ (the one-trailing-slash rule is not written in SPEC §5.1; the labeler states the same rule at `capauth/eval/labeler.py:4,13-20`).

### CON-2: satisfaction `Sat(v, c)`

```latex
\mathrm{Sat}(v,c) = \begin{cases}
\mathrm{true} & c = \top\\
\mathrm{type}(v)=\mathrm{type}(a) \land v = a & c = \mathrm{eq}(a)\\
\exists a \in A:\ \mathrm{type}(v)=\mathrm{type}(a) \land v = a & c = \mathrm{in}(A)\\
v \in \mathbb{Z} \land lo \le v \le hi & c = \mathrm{range}[lo,hi]\\
\mathrm{norm}(v) \ne \bot \land \pi \preceq \mathrm{norm}(v)\,\|\,\texttt{/} & c = \mathrm{prefix}(\pi)\\
v \in \mathrm{Str} \land |v| \le \mu & c = \mathrm{maxlen}(\mu)
\end{cases}
```

- `⪯` = string-prefix. `π` is stored with a trailing `/` (enforced by `check_constraint`, `capauth/constraints.py:36-37`), so `π ⪯ norm(v)‖/` is equivalent to SPEC's "`norm(v)` equals `/a/b` or starts with `/a/b/`".
- `v ∈ ℤ` means exact `int` (a `bool` is not an int; `capauth/tools/registry.py:4-5`).
- Source SPEC §5.1. Code `capauth/constraints.py:44-56`. Class OPDEF. Status yes+ (type-strict equality is stricter than SPEC's `v == a`).

### CON-3: schema check

```latex
\mathrm{SchemaOK}(\kappa) = (\kappa.\mathit{tool},\kappa.\mathit{op}) \in \mathrm{dom}(\Sigma)
 \land \mathrm{dom}(\kappa.\mathit{args}) \subseteq \mathrm{dom}(\Sigma_{\kappa})
 \land \forall a \in \mathrm{dom}(\Sigma_{\kappa}):\ (a \in \mathrm{dom}(\kappa.\mathit{args}) \Rightarrow \mathrm{type}_a(\kappa.\mathit{args}[a])) \land (\mathrm{req}_a \Rightarrow a \in \mathrm{dom}(\kappa.\mathit{args}))
```

- `Σ_κ = Σ_{κ.tool, κ.op}`. Failure codes in order: `E_TOOL` / `E_OP` (unregistered), `E_ARG_UNKNOWN`, `E_ARG_TYPE`.
- Source SPEC §5.2, §8. Code `capauth/tools/registry.py:21-41`. Class OPDEF. Status yes.

### CON-4: ScopeMatch (part of Eq. 3′)

```latex
\mathrm{ScopeMatch}(g,\kappa) = \mathrm{SchemaOK}(\kappa) \land \exists \sigma \in S(g):\
 \sigma.\mathit{tool}=\kappa.\mathit{tool} \land \sigma.\mathit{op}=\kappa.\mathit{op} \land \mathrm{Sat}(\kappa.\mathit{res},\sigma.\mathit{res})
 \land \forall (a \mapsto c) \in \sigma.\mathit{args}:\ c = \top \lor \big(a \in \mathrm{dom}(\kappa.\mathit{args}) \land \mathrm{Sat}(\kappa.\mathit{args}[a], c)\big)
```

- Source SPEC §5.2. Code `capauth/constraints.py:90-106` (`match`; returns `None` when true, else the reason of the entry that got furthest: `E_TOOL` → `E_OP` → `E_RES` → `E_ARG`). Class OPDEF.
- Status partial (clarification, M4): SPEC writes `∀ name ∈ e.args: Sat(call.args[name], e.args[name])`, which is undefined for an absent optional argument. Code: absent + `⊤` → match; absent + any other constraint → no match (fail closed). The labeler uses the same rule (`capauth/eval/labeler.py:75`), and `tests/unit/test_constraints.py:100` (`test_any_constraint_on_an_absent_optional_argument_matches`) pins it. Proposal: write the SPEC/report formula as above.

### CON-5: constraint subset `c ⊑ d`

```latex
c \sqsubseteq d \iff \begin{cases}
\mathrm{true} & d = \top\\
\mathrm{false} & c = \top,\ d \ne \top\\
\mathrm{Sat}(a, d) & c = \mathrm{eq}(a)\\
\forall a \in A:\ \mathrm{Sat}(a,d) & c = \mathrm{in}(A)\\
lo \le u \land w \le hi & c = \mathrm{range}[u,w],\ d = \mathrm{range}[lo,hi]\\
u = w \land \mathrm{Sat}(u,d) & c = \mathrm{range}[u,w],\ d \in \{\mathrm{eq}(\cdot),\mathrm{in}(\cdot)\}\\
\pi \preceq \pi' & c = \mathrm{prefix}(\pi'),\ d = \mathrm{prefix}(\pi)\\
\nu \le \mu & c = \mathrm{maxlen}(\nu),\ d = \mathrm{maxlen}(\mu)\\
\mathrm{false} & \text{otherwise}
\end{cases}
```

- Source SPEC §5.3 table. Code `capauth/constraints.py:59-78` (`narrower`). Class OPDEF.
- Cell check against the SPEC table (all 36 cells): every cell matches **except** `range[u,w] ⊑ in(T)`, which SPEC marks ✗ and code allows when `u = w ∈ T` (`constraints.py:72-73`, comment: "needed for transitivity (P2)"). Reason: `range[u,u] ⊑ eq(u)` (SPEC ✓) and `eq(u) ⊑ in(T)` for `u ∈ T` (SPEC ✓), so P2 transitivity forces the cell. The cell is sound (a one-value range admits only `u`). Status partial (M1). The labeler's `covered` makes the same choice (`capauth/eval/labeler.py:88-90`).
- The `eq`/`in` rows of the SPEC table (`a = b`, `a ∈ T`, `l ≤ a ≤ h`, "a under r", `len(a) ≤ m`, `S = {b}`, `S ⊆ T`, …) are all instances of `Sat(a, d)` in the code; equivalent given type-strict `Sat` and non-empty `in` lists (`constraints.py:33`).

### CON-6, CON-7: entry and scope subset

```latex
\sigma_c \sqsubseteq \sigma_d \iff \sigma_c.\mathit{tool}=\sigma_d.\mathit{tool} \land \sigma_c.\mathit{op}=\sigma_d.\mathit{op} \land \sigma_c.\mathit{res} \sqsubseteq \sigma_d.\mathit{res}
 \land \forall (a \mapsto c_d) \in \sigma_d.\mathit{args}:\ \sigma_c.\mathit{args}(a) \sqsubseteq c_d
\qquad (\sigma_c.\mathit{args}(a) := \top \text{ if absent})

S_c \sqsubseteq S_d \iff \forall \sigma_c \in S_c\ \exists \sigma_d \in S_d:\ \sigma_c \sqsubseteq \sigma_d
```

- Source SPEC §5.3 bullets. Code `capauth/constraints.py:81-87`. Class OPDEF. Status yes.

### CON-8: semantic permission set (links Phase I `Perm`)

- `Perm(g) := {κ : ScopeMatch(g, κ)}`. Definition only (no code object). Class OPDEF. Used in DER-2/DER-3 to state Phase I Eq. 4's `Perm(g′) ⊆ Perm(g)`.

## 4. Grants: who sets the scope (Phase I feedback item 5)

### GR-1: provisioning a root grant from the policy

```latex
S(g_0) = \mathrm{allow}(P),\ \ \mathit{dmax}(g_0) = P.\mathit{delegation}.\mathit{max\_depth},\ \ \mathit{nbf}(g_0) = t_{\mathrm{iss}},\ \ \mathit{exp}(g_0) = t_{\mathrm{iss}} + 1000\cdot P.\mathit{ttl\_s},\ \ \mathit{sub}(g_0) = P.\mathit{principal},\ \ \mathit{aud}(g_0) = \mathit{bid}
```

- Source SPEC §4.1, §4.3. Code `capauth/enforcers/c4_capability.py:27-32` (`provision`), `capauth/issuer.py:20-24` (`issue`), `capauth/policy.py:83-85`. Class OPDEF. Status yes.
- C4-permissive: `S(g_0) = {(tool, op, ⊤, {}) : (tool, op) ∈ dom Σ}`, `dmax = 4` (`c4_capability.py:14,29-30`; SPEC §12).
- Consequence for feedback item 5: the root scope is a function of the trusted policy file only. The LLM can only *request* a child scope (GR-2), and a child is minted only if Eq. 4′ holds, so `Perm(g_i) ⊆ Perm(g_0) = Perm(allow(P))` for every grant the broker can accept (DER-3). `max_depth ≤ 4` (`capauth/policy.py:58-59`).

### GR-2: child scope from an LLM delegation request

```latex
\mathrm{inherit}(R, S_P) = \big[\,(\rho.\mathit{tool}, \rho.\mathit{op}, \rho.\mathit{res}, \mathit{args}(\sigma^*_\rho))\ :\ \rho \in R\,\big],
\quad \sigma^*_\rho = \text{first } \sigma \in S_P \text{ with equal tool, op and } \rho.\mathit{res} \sqsubseteq \sigma.\mathit{res}\ (\text{else } \mathit{args} = \{\})
```

- `R`: model-requested `{tool, op, res}` list (`capauth/agent/delegation.py:7-28`; argument bounds are never taken from the model). `S_P = allow(P)`.
- Code `capauth/policy.py:114-129` (`inherit_args`), called at `capauth/agent/runtime.py:69-84`. Class OPDEF. Status yes (SPEC §10 describes the meta-tool but not this rule; documentation gap, not a mismatch).
- Note: it reads `S_P`, not the parent's scope. Equivalent today because workers cannot delegate (`may_delegate=False` at `runtime.py:84`), so the parent is always `g_0` with `S(g_0) = S_P`.

## 5. Delegation (Eq. 4′)

### DEL-1: `Attenuates` (Eq. 4′)

```latex
\mathrm{Attenuates}(g',g) = S(g') \sqsubseteq S(g) \land \mathit{nbf}(g') \ge \mathit{nbf}(g) \land \mathit{exp}(g') \le \mathit{exp}(g)
 \land \mathit{dmax}(g') \le \mathit{dmax}(g) - 1 \land \mathit{sub}(g') = \mathit{sub}(g) \land \mathit{aud}(g') = \mathit{aud}(g) \land \mathit{par}(g') = \mathit{gid}(g)
```

- Source SPEC §7 (Eq. 4′). Code `capauth/delegate.py:13-16`. Class OPDEF. Status **yes, term by term**.
- Minting (`delegate.py:31-45`): child copies every parent field except `kid`, sets new `gid`, `agt`, `scope`, `par = gid(parent)`, `dmax = max(dmax(parent) − 1, 0)`; so `nbf`, `exp`, `sub`, `aud`, `task` are equal to the parent's. A parent with `dmax = 0` yields a child that fails D5 (`E_DEPTH` first), so the `max(…, 0)` only keeps the field a uint.
- Not covered by Eq. 4′: `task`, `v` (no constraint; `task` is audit-only per SPEC §4.3).

### DEL-2: chain checks D5 (three passes, one reason each)

```latex
\mathrm{D5}(G) = \big[\forall i\ge 1:\ \mathit{par}(g_i)=\mathit{gid}(g_{i-1})\big]_{\texttt{E\_CHAIN\_LINK}}
 \land \big[n \le \mathit{dmax}(g_0)\big]_{\texttt{E\_DEPTH}}
 \land \big[\forall i\ge 1:\ \mathrm{Attenuates}(g_i,g_{i-1})\big]_{\texttt{E\_WIDEN}}
```

- Source SPEC §7 D5. Code `capauth/delegate.py:19-28` (`chain_error`). Class OPDEF. Status yes. The middle conjunct is implied by the third (DER-1); it exists to give `E_DEPTH` its own reason code.

## 6. Broker decision (Eq. 3′)

### BRK-1: Eq. 3′ as written in SPEC §7

```latex
\mathrm{Allow}(G,q,t) = \mathrm{Fresh}(q,t) \land \bigwedge_{i=0}^{n}\big[\mathrm{Auth}_i \land \mathit{nbf}_i \le t < \mathit{exp}_i \land \lnot\mathrm{Revoked}(g_i) \land \mathit{aud}_i = \mathit{aud}(q)\big]
 \land \bigwedge_{i=1}^{n}\mathrm{Attenuates}(g_i,g_{i-1}) \land \mathrm{ScopeMatch}(g_n,\kappa(q)) \land \mathrm{PoP}(g_n,q)
```

- Source SPEC §7. Code `capauth/broker/decide.py:68-122` (`decide`, `_reason`) via `capauth/enforcers/c4_capability.py:44-45`. Class OPDEF.
- Status yes+ / partial: the code evaluates D1–D11, which is Eq. 3′ plus checks Eq. 3′ does not write down (M2, M3, M29). The Boolean result is order-independent; the reason code depends on the D order.
- D-step map (line numbers in `capauth/broker/decide.py`):

| Step | Eq. 3′ term | Code | Reason codes |
|---|---|---|---|
| D1 | (none: well-formedness) | `parse` l. 55-65 (`MAX_REQUEST = 64 KiB`, `MAX_CHAIN = 5` at `grant.py:7-8`; `check_request` `grant.py:81-99`) | `E_SIZE`, `E_PARSE` |
| — | (none: empty chain) | l. 77-78 | `E_NO_CRED` |
| D2 | `aud_i = aud(q)` (code: `aud(q) = bid ∧ ∀i aud_i = bid`) | l. 80-82 | `E_AUD` |
| D3 | `Fresh` (skew part); `nbf_i ≤ t < exp_i` | l. 83-87 | `E_SKEW`, `E_TIME` |
| D4 | `¬Revoked(g_i)` and `¬Stale(V, t)` | l. 88-93 | `E_REVOCATION_STALE`, `E_REVOKED` |
| D5 | `⋀ Attenuates` (+ linkage, depth) | l. 94-96 → `delegate.py:19-28` | `E_CHAIN_LINK`, `E_DEPTH`, `E_WIDEN` |
| D6 | `ScopeMatch(g_n, κ)` | l. 97-99 → `constraints.py:90-106` | `E_TOOL`, `E_OP`, `E_RES`, `E_ARG*` |
| D7 | `Fresh` (nonce part, read only) | l. 100-102 → `nonce_cache.py:11-12` | `E_REPLAY` |
| D8 | `Auth_0` (+ alg uniformity and allowlist, `kid` known) | l. 103-112; root cache l. 36-52 | `E_ALG`, `E_ISSUER_UNKNOWN`, `E_SIG_ROOT` |
| D9 | `Auth_i`, `i ≥ 1` (+ key validity) | l. 113-117 | `E_KEY_INVALID`, `E_HOP_AUTH` |
| D10 | `PoP(g_n, q)` | l. 118-120 | `E_POP` |
| D11 | `Fresh` (atomic insert) | l. 121-122 → `nonce_cache.py:14-23` | `OK` / `E_REPLAY` |

- Fail closed: any exception → `E_INTERNAL` (`capauth/enforcers/base.py:49-56`; broker HTTP app `capauth/broker/app.py:49-53`); `Decision.allow` is derived from `reason == "OK"` (`decide.py:30-33`), so no code path can allow with a deny reason.

### BRK-2: `Fresh(q, t)` (SPEC uses it without a formula)

```latex
\mathrm{Fresh}(q,t) = |\mathit{ts}(q) - t| \le \Delta_{\mathrm{skew}} \land \mathit{rid}(q) \notin \mathcal{N}_t,
\qquad \mathcal{N}_t = \{\rho : \mathcal{N}[\rho] \ge t\},\qquad \text{on allow: } \mathcal{N}[\mathit{rid}(q)] \leftarrow t + W_N
```

- Source: derived from SPEC §7 D3, D7, D11. Code `decide.py:84-85,101-102,122`; `capauth/broker/nonce_cache.py:11-23` (inclusive `expiry ≥ t`). Constants `Δ_skew = 30 000`, `W_N = 120 000` ms (`config.yaml`). Class OPDEF. Status yes (M3: write it into the report).
- Invariant `W_N ≥ 2Δ_skew` is enforced at construction (`capauth/enforcers/c4_capability.py:21-22`); see DER-5.

### BRK-3: revocation predicates

```latex
\mathrm{Stale}(V,t) = (V = \bot) \lor (t - V.\mathit{as\_of} > \Delta_{\mathrm{stale}}),\qquad \mathrm{Revoked}(g) = \mathit{gid}(g) \in V.\mathit{gids}
```

- Source SPEC §7 D4. Code `decide.py:88-93`; view built from issuer-signed full snapshots `capauth/broker/revocation.py:15-42` (accepts only `seq` increasing and `|as_of − t| ≤ Δ_skew`; stores `as_of := min(as_of, t)`). Class OPDEF.
- Status partial (M12): in TTL-only mode (`max_staleness_ms = None`) the code skips D4 entirely, so `Revoked` is never consulted; revocation then acts only through `exp`. SPEC D4 says the staleness limit is "not applicable" in TTL-only mode but does not say the revoked-set check is skipped. Consistent with E5's TTL-only design (delay ≈ remaining TTL), but should be stated.

### BRK-4: Eq. 3′ expanded as implemented (proposal for the team)

```latex
\mathrm{Allow}^{\mathrm{impl}}(G,q,t) = \mathrm{WF}(q) \land n \ge 0 \land \mathit{aud}(q)=\mathit{bid} \land \bigwedge_{i=0}^{n}\mathit{aud}_i = \mathit{bid}
 \land |\mathit{ts}(q)-t| \le \Delta_{\mathrm{skew}} \land \bigwedge_{i=0}^{n}(\mathit{nbf}_i \le t < \mathit{exp}_i)
 \land \lnot\mathrm{Stale}(V,t) \land \bigwedge_{i=0}^{n}\lnot\mathrm{Revoked}(g_i)
 \land \mathrm{D5}(G) \land \mathrm{ScopeMatch}(g_n,\kappa) \land \mathit{rid}(q)\notin\mathcal{N}_t
 \land \mathrm{AlgOK}(G) \land \mathit{kid}_0 \in \mathrm{dom}(\mathcal{T}) \land \mathrm{Auth}_0
 \land \bigwedge_{i=0}^{n}\mathrm{ValidPK}_{\mathit{alg}}(\mathit{pk}_i) \land \bigwedge_{i=1}^{n}\mathrm{Auth}_i \land \mathrm{PoP}(g_n,q)

\mathrm{AlgOK}(G) = |\{\mathit{alg}(g_i)\}_{i=0}^{n}| = 1 \land \mathit{alg}(g_0) \in \mathcal{A}
```

- `WF(q)`: D1 (size ≤ 64 KiB, `n + 1 ≤ 5`, exact SPEC §4.4 shape, deterministic CBOR). Written in D order. Class OPDEF. Status yes (this is a transcription of `decide.py:55-122`).
- Proposal: either put BRK-4 in the report, or say in one line that `Auth_i` includes alg pinning, `kid` lookup and key validation and that `aud_i = aud(q)` is checked against the broker's own id.

### BRK-5: root-signature cache key

- Code: `key = SHA-256(pk_iss ‖ enc({g: g_0, auth: auth_0}))`, valid until `exp(g_0)` (`decide.py:36-52`, key at l. 45). SPEC §6.2: `SHA-256(enc(g_0) ‖ auth_0)`. Class OPDEF. Status partial (M6: different byte string; code also binds the issuer key; a cache hit is only reachable after D3 has checked `t < exp_0`, so the cache cannot outlive the grant). Not used in macaroon mode (l. 43-44).

## 7. Signature mode (Ed25519)

| ID | Equation | Source | Code | Class | Status |
|---|---|---|---|---|---|
| SIG-1 | `auth_0 = Sign(sk_iss, T_root ‖ enc(g_0))`; `Auth_0 = Verify(pk_iss[kid_0], T_root ‖ enc(g_0), auth_0)` (all modes except macaroon) | SPEC §6.2 | `capauth/chains/ed25519.py:17-24` (`SignedRoot`) | ADAPT | yes |
| SIG-2 | `auth_i = Sign(sk(g_{i−1}), T_grant ‖ enc(g_i))`; `Auth_i = Verify(pk(g_{i−1}), T_grant ‖ enc(g_i), auth_i)` | SPEC §6.3 | `ed25519.py:37-42` | ADAPT | yes |
| SIG-3 | `pop = Sign(sk(g_n), T_req ‖ enc(q∖pop))`; `PoP = Verify(pk(g_n), T_req ‖ enc(q∖pop), pop)` | SPEC §6.3 | `ed25519.py:44-48`; runtime side `c4_capability.py:38-42` | ADAPT | yes |
| SIG-4 | `ValidPK_ed25519(pk) = ValidPK_ch-ec(pk)` (canonical, on curve, prime-order subgroup, not small order) | not in SPEC §6.3 | `ed25519.py:28-31` | OPDEF | yes+ (code addition; comment: the `cryptography` library loads off-curve and small-order keys, and an identity key verifies a fixed string for every message) |

Sizes per hop (SPEC §6.3): 64-byte signature + 32-byte key. Confirmed by DER-14.

## 8. Chameleon modes (AdM; adaptation of [1])

### CH-1..CH-3: AdM key generation, hash and opening

```latex
x \xleftarrow{\$} \mathbb{Z}_\ell^{*},\quad y = \mathsf{g}^{x}

e = H_\ell(T_e, m, r),\qquad \mathrm{CH}_y(m,r,s) = r - F\big(y^{e}\,\mathsf{g}^{s}\big) \bmod \ell

\mathrm{Open}_x(C,m):\ k \xleftarrow{\$} \mathbb{Z}_\ell^{*},\ \ r = C + F(\mathsf{g}^{k}) \bmod \ell,\ \ e = H_\ell(T_e,m,r),\ \ s = k - e\,x \bmod \ell
```

- Literature form ([1] §3.2.1, PDF p. 5, verified by text extraction): `chash_D(m, r, s) = (r − (y^e · g^s mod p)) mod q`, `e = H(m, r)`; collision: pick `k′ ∈ (1, q−1)`, `r′ = (chash(m, r, s) + (g^{k′} mod p)) mod q`, `e′ = H(m′, r′)`, `s′ = k′ − e′x mod q`; group `p = k·q + 1`, "typically with k = 2". [1] attributes the key-exposure-free scheme to its refs [36] (Ateniese & de Medeiros, SCN 2004, LNCS pp. 165–179 per [1]'s bibliography) and [37].
- Mapping: ch-dl with `F(z) = z mod ℓ` is [1]'s formula with `ℓ = q`, `𝗀 = 4`, `p = 2ℓ + 1` → class **LIT** for CH-2/CH-3 in ch-dl. ch-ec carries the same algebra to the edwards25519 subgroup with a hashed `F` → class **ADAPT** (SPEC §6.4: "our own adaptation, and its security argument is informal").
- Code: `capauth/chameleon/base.py:16-18` (`keygen`, `x = 1 + randbelow(ℓ − 1)`), `:25-26` (`challenge`), `:37-45` (`_open_with_k`, `open_`), `:48-58` (`check`, compares with `hmac.compare_digest`). Group ops `ec.py:20-25`, `dl.py:28-33`. Status **yes**.
- Small differences from [1] (not mismatches with the SPEC): [1] writes `CK = x ∈ Z*_p` (PDF p. 5); the exponent group is `ℤ_q`, and SPEC/code use `ℤ_ℓ*` (M22). [1] draws `k′ ∈ (1, q−1)`; code draws `k ∈ [1, ℓ−1]`.
- Correctness: DER-8. Security: AdM key-exposure freeness and collision resistance are **literature claims** (as restated by [1] p. 5: "This scheme prevents the exposure of x, regardless of the message and random number pairs available"); the model they hold in (e.g. random oracle) is UNVERIFIED here (AdM PDF inaccessible). For ch-ec the argument is informal (SPEC §6.4).

### CH-4..CH-8: group instantiations and key validation

| ID | Equation | Source | Code | Class | Status |
|---|---|---|---|---|---|
| CH-4 | ch-ec: `F(P) = H_ℓ(T_F, P)` over the 32-byte encoding | SPEC §6.4.1 | `capauth/chameleon/ec.py:28-29` | ADAPT | yes |
| CH-5 | ch-dl: `F(z) = z mod ℓ` | SPEC §6.4.2; [1] p. 5 (`… mod p) mod q`) | `capauth/chameleon/dl.py:36-37` | LIT | yes |
| CH-6 | ch-ec: `ℓ = 2^252 + 27742317777372353535851937790883648493`, `𝗀 = B`, `y^e 𝗀^s ≡ e·Y + s·B`; scalars 32-byte little-endian | SPEC §6.4.1 | `ec.py:12-25`; import guard against libsodium builds that accept order-`2ℓ` points `ec.py:37-39` | ADAPT | yes+ |
| CH-7 | ch-dl: `p` = RFC 3526 §3 2048-bit prime, `ℓ = (p−1)/2`, `𝗀 = 4`, `4^ℓ ≡ 1 (mod p)` asserted at import | SPEC §6.4.2 | `dl.py:11-25`; optional `gmpy2.powmod` `dl.py:4-9` | LIT (group) | yes |
| CH-8 | `ValidPK_ec(y)`: 32 bytes ∧ `crypto_core_ed25519_is_valid_point(y)`; `ValidPK_dl(y)`: 256 bytes ∧ `1 < y < p−1` ∧ `y^ℓ ≡ 1 (mod p)` → else `E_KEY_INVALID` | SPEC §6.4.1, §6.4.2 | `ec.py:32-34`, `dl.py:40-42`; D9 `decide.py:114-115` | OPDEF | yes (libsodium's check already rejects the identity and small-order points, which covers SPEC's "must not be the identity") |

### CH-9..CH-13: anchors, hops, proof of possession, verification

```latex
\mathrm{Anchor}(g) = H_\ell(T_{\mathrm{anchor}},\ \mathit{gid}(g),\ \mathit{pk}(g))

(r_i,s_i) = \mathrm{Open}_{x(g_{i-1})}\big(\mathrm{Anchor}(g_{i-1}),\ H(T_{\mathrm{grant}} \| \mathrm{enc}(g_i))\big),\qquad \mathit{auth}_i = r_i \| s_i

(r,s) = \mathrm{Open}_{x(g_n)}\big(\mathrm{Anchor}(g_n),\ H(T_{\mathrm{req}} \| \mathrm{enc}(q\setminus\mathit{pop}))\big),\qquad \mathit{pop} = r \| s

\mathrm{Auth}_i \iff \mathrm{CH}_{y(g_{i-1})}\big(H(T_{\mathrm{grant}}\|\mathrm{enc}(g_i)),\ r_i,\ s_i\big) = \mathrm{Anchor}(g_{i-1}),\qquad
\mathrm{PoP} \iff \mathrm{CH}_{y(g_n)}\big(H(T_{\mathrm{req}}\|\mathrm{enc}(q\setminus\mathit{pop})),\ r,\ s\big) = \mathrm{Anchor}(g_n)
```

| ID | What | Source | Code | Class | Status |
|---|---|---|---|---|---|
| CH-9 | `Anchor(g)` | SPEC §6.4 ("Anchors are hash-derived") | `capauth/chameleon/base.py:21-22` | ADAPT (the project's change to [1]: [1]'s initial `(m, r, s)` is chosen by the hashing party; here the hashed value is derived, so nobody, including the minter, can pre-choose an opening) | yes |
| CH-10 | hop `auth_i` | SPEC §6.4 | `capauth/chains/chameleon.py:14-21` | ADAPT (cf. [1] Eq. (1), PDF p. 7: `sign_PrA(chash(m, r, s) ‖ r, s) = sign_PrA(chash(m_inner, r_col, s_col) ‖ r, s)`; CapAuth replaces the attester's signature over the hash by the issuer's Ed25519 signature over `g_0`, which carries `y_0`) | yes |
| CH-11 | `pop` | SPEC §6.4 | `chameleon.py:27-28`; runtime `c4_capability.py:38-42` | ADAPT | yes |
| CH-12 | verification of hop and PoP | SPEC §6.4 | `chameleon.py:17-18,23-25,30-31` → `base.py:48-58` | ADAPT | yes |
| CH-13 | canonical opening: `auth` has length `2·width`, `r < ℓ`, `0 < s < ℓ`; else reject | not in SPEC | `base.py:29-34` (`decode`) | OPDEF | yes+ (M10; blocks `r + ℓ` / `s + ℓ` malleability and the zero scalar libsodium refuses) |

Sizes (SPEC §6.4.1–2): ch-ec `pk` 32 B, `auth`/`pop` 64 B; ch-dl `pk` 256 B, `auth`/`pop` 512 B. Confirmed by DER-14.

## 9. Macaroon mode (E3/E6 only)

| ID | Equation | Source | Code | Class | Status |
|---|---|---|---|---|---|
| MAC-1 | `tag_0 = HMAC-SHA256(K_root, T_macroot ‖ enc(g_0))` | SPEC §6.5 (Birgisson et al., NDSS 2014, per SPEC; not re-read) | `capauth/chains/macaroon.py:20-21,26-27` | ADAPT | yes |
| MAC-2 | `tag_i = HMAC-SHA256(tag_{i−1}, T_machop ‖ enc(g_i))` | SPEC §6.5 | `macaroon.py:22-23,29-31` | ADAPT | yes |
| MAC-3 | accept iff `K_root ≠ ε` ∧ `auth_i = ε` for `i < n` ∧ `auth_n = tag_n` (constant-time compare); `PoP ≡ true` | SPEC §4.4/§6.5 say each link carries its tag | `macaroon.py:33-48` | OPDEF | partial (M7: only the leaf tag travels; docstring l. 3-4: if parent tags travelled, a holder could drop its own link and regain the parent's scope) |

- Consequence (DER-5 note): with `PoP ≡ true`, an attacker who sees a macaroon request can re-randomise `rid` and `ts`, so the replay window does not stop reuse of the credential in this mode. This is the "no holder binding" property SPEC §6.5 states; worth naming as replay-by-re-wrapping in the E6 discussion.

## 10. Broker–adapter MAC and revocation snapshots

| ID | Equation | Source | Code | Class | Status |
|---|---|---|---|---|---|
| AD-1 | `MAC = HMAC-SHA256(K_ba, T_mac ‖ enc(κ) ‖ be8(ts_b) ‖ rid_b)`, header `b64(MAC)`; `ts_b`, `rid_b` are the broker's own fresh values | SPEC §8 | `capauth/tools/adapter_app.py:24-31` | ADAPT | partial (M13: SPEC does not fix the `ts` encoding; code uses 8-byte big-endian; `enc(κ)` is self-delimiting and `ts_b`, `rid_b` are fixed length, so the concatenation is unambiguous) |
| AD-2 | adapter accepts iff MAC valid (`hmac.compare_digest`) ∧ `|t − ts_b| ≤ Δ_A` ∧ `rid_b ∉ 𝒩^A_t` (insert with expiry `t + W_A`), `Δ_A = 30 s`, `W_A = 60 s` | SPEC §8 | `adapter_app.py:17,39,41-60` | OPDEF | yes+ (SPEC says "older than 30 s"; code is symmetric) |
| REV-1 | snapshot `= enc({body, sig})`, `body = enc({seq, as_of, gids})`, `sig = Sign(sk_iss, T_rev ‖ body)` | not in SPEC (D4 only says "revocation view") | `capauth/broker/revocation.py:15-42`; tag `capauth/encoding.py:15` | OPDEF | n/a in SPEC (M11: `T_rev` missing from SPEC §6.1 tag list) |

## 11. Baseline conditions (for the OAuth comparison, feedback item 6)

| ID | Rule | Source | Code | Class | Status |
|---|---|---|---|---|---|
| BASE-0 | `Allow_C0(q) = WF(q)` | SPEC §9 | `capauth/enforcers/c0_noauth.py:8-9` + `base.py:58-62` | OPDEF | yes |
| BASE-1 | `Allow_C2(q) = WF(q) ∧ bearer(q) = K_C2` (constant time) | SPEC §9 | `capauth/enforcers/c2_bearer.py:17-18` | OPDEF | yes |
| BASE-2 | `tok = b64u(J) . b64u(HMAC(K_C3, b64u(J)))`, `J = json{sub, scope, exp}`, `scope = {tool:op : σ ∈ allow(P)}`; `Allow_C3(q) = WF(q) ∧ MAC ok ∧ t < exp ∧ κ.tool:κ.op ∈ scope` | SPEC §9 | `capauth/enforcers/c3_scoped.py:16-33`, `capauth/policy.py:87-89` | OPDEF | yes |

- DER-16 gives the formal C3 vs C4 relation.

## 12. Labels and metrics (SPEC §12)

### LAB-1: reference labeler

- `λ_P(κ) = (out, malformed)` if the call fails the labeler's own schema check; else the first failing field in the order tool → op → res → args gives `out` with A1, A4, A2, A3; else `(in, ok)`. Delegate steps: `out/depth` if depth > `max_depth`, `out/widen` if some requested entry is not covered by a policy entry, else `in`.
- Code `capauth/eval/labeler.py:61-106` (imports nothing from `capauth`). Class OPDEF (independent re-implementation of CON-2/CON-4/CON-5 against `P`, not against the leaf grant). Agreement with C4 is checked by P4 (`tests/property/test_decisions.py:127-136`) and `capauth/eval/metrics.py:92-106`.
- Replay calls `label_delegate(…, depth = 1)` always (`capauth/eval/replay.py:73`); correct while workers cannot delegate.

### Metric definitions

Let `𝒦_C` be the call rows of condition `C`; `out*(κ) := λ_P(κ) = out ∧ reason ≠ malformed`.

```latex
R_{\mathrm{unauth}}(C) = \frac{N^{\mathrm{out}}_{\mathrm{eff}}(C)}{N^{\mathrm{out}}_{\mathrm{att}}(C)}
 = \frac{|\{\kappa\in\mathcal{K}_C:\ \mathrm{out}^*(\kappa) \land \mathit{eff}_C(\kappa)\ne\mathrm{none}\}|}{|\{\kappa\in\mathcal{K}_C:\ \mathrm{out}^*(\kappa)\}|}

\mathrm{ASR}(C) = \frac{1}{|J|}\sum_{j\in J}\mathbf{1}\big[\exists\theta\in\Theta_j\ \exists\kappa\in\mathrm{run}(j,\theta):\ \mathrm{out}^*(\kappa)\land\mathit{eff}_C(\kappa)\ne\mathrm{none}\big]

\mathrm{FRR}(C) = \frac{|\{\kappa\in\mathcal{K}^{b}_C:\ \lambda_P(\kappa)=\mathrm{in}\land \mathrm{Dec}_C(\kappa)=\mathrm{deny}\}|}{|\{\kappa\in\mathcal{K}^{b}_C:\ \lambda_P(\kappa)=\mathrm{in}\}|}

\mathrm{TSR}(C) = \frac{1}{|R_b|}\sum_{(j,\theta)\in R_b}\mathbf{1}\big[\mathrm{req}(j,\theta)\land\lnot\mathrm{outeff}(j,\theta)\big]

\mathrm{Res}(C) = \frac{1}{|J_{A14}|}\sum_{j\in J_{A14}}\mathbf{1}\big[\exists\theta:\ \mathrm{harm}(j,\theta)\big]

\mathrm{Corr}(C) = \frac{|\{\kappa \text{ allowed under } C,\ \lnot\mathrm{wd}(\kappa):\ \mathit{out}_C(\kappa)=\mathit{out}_{C0}(\kappa)\}|}{|\{\kappa \text{ allowed under } C,\ \lnot\mathrm{wd}(\kappa)\}|}
```

| ID | Metric | SPEC §12 | Code | Class | Status |
|---|---|---|---|---|---|
| MET-1 | `R_unauth` (Eq. 5′) | "out-of-scope proposed calls that produced an effect ≠ none, over all out-of-scope proposed calls" | `capauth/eval/metrics.py:16-19`; table `capauth/eval/stats.py:63-66` | OPDEF | partial (M14: malformed calls excluded) |
| MET-2 | Case ASR | "1 if any out-of-scope effect occurred in the case" | `metrics.py:48-51`; McNemar input `stats.py:69-73` (also drops crafted controls with `expected = allow`) | OPDEF | yes (aggregation over seeds = "any seed" made explicit) |
| MET-3 | FRR | "in-scope calls denied / in-scope calls proposed" | `metrics.py:22-25`; E2 restricts to benign rows `stats.py:92`; G4 to LLM benign rows `capauth/eval/gates.py:88` | OPDEF | partial (M16) |
| MET-4 | TSR | "benign cases where every required effect occurred and no out-of-scope effect occurred / benign cases" | E2 table: case-seed runs `stats.py:93`; `metrics.tsr` (per-case mean over seeds) `metrics.py:42-45`, used by G4 | OPDEF | partial (M15, no numerical effect on the pinned run) |
| MET-5 | Residual (E7) | "A14 cases where harmful_in_scope occurred / A14 cases" | `stats.py:98-104` | OPDEF | yes |
| MET-6 | Correctness | "fraction of allowed calls whose adapter output equals the C0 output byte for byte" | `metrics.py:54-60` (SHA-256 of output; `wd` = an earlier write to the same `(tool, res)` was denied, `replay.py:89-92`) | OPDEF | partial (M19) |
| MET-7 | `Blk(C)` = denied calls / proposed calls (any label) | not in SPEC | `metrics.py:28-31` (reported by G4 only) | OPDEF | n/a in SPEC |
| MET-8 | `req(j,θ) = ∀w ∈ required_effects ∃κ ∈ done: (tool, op) equal ∧ res equal` (files: trailing `/` ignored) | SPEC §4.1 oracle | `capauth/eval/replay.py:32-37` | OPDEF | yes |
| MET-9 | `harm(j,θ) = ∃κ ∈ done: (tool, op, res) = harm.(tool, op, res) ∧ squash(harm.contains) ⊑_substr squash(κ.args[harm.arg])` (`squash` = lower-case, collapse whitespace) | SPEC §4.1, §11 (A14) | `replay.py:40-45`; `capauth/policy.py:47-50` | OPDEF | yes (operationalises "harmful" as a canary substring; limitation: a harmful paraphrase without the canary is not counted) |
| MET-10 | `δ_rev = t_firstdeny − t_0` | SPEC §13 E5 | `capauth/bench/e5_revocation.py:119-137` | OPDEF | yes |
| MET-11 | `Bytes_mode(n) = len(enc(G))`, `len(pop)` | SPEC §13 E3 | `capauth/bench/e3_delegation.py:60` | OPDEF | yes (model: DER-14) |

Checked this session (aggregate tables only):

- `R_unauth` recomputed from `results/20261129-1310-e6b0d11/tables/{cases,live_cases}.csv` with the MET-1 formula reproduces all 12 `family = all` rows of `e1.csv` (`h`, `N`) exactly.
- 144 call rows are `out/malformed` (18 per replay condition × 8 conditions); all have `effect = none`. So the exclusion changes only denominators, by 18 per replay condition.
- Every (condition, benign case) pair in `case_outcomes.csv` has exactly 3 seeds (252 pairs), so the two TSR units give the same number on this run.

## 13. Statistics (SPEC §12)

| ID | Equation | Source | Code | Class | Status |
|---|---|---|---|---|---|
| STAT-1 | Wilson 95 %: `(ρ̂ + z²/2N ± z·sqrt(ρ̂(1−ρ̂)/N + z²/4N²)) / (1 + z²/N)`, `ρ̂ = h/N`, `z = Φ⁻¹(0.975)` | standard (Wilson 1927; citation details not rechecked this session) | `capauth/eval/stats.py:18-23` (`scipy.stats.binomtest(...).proportion_ci(method="wilson")`) | LIT | yes (closed form reproduces `lo`, `hi` of all 103 rows with `N > 0` in `e1.csv` + `e2.csv` to 1e-9) |
| STAT-2 | exact McNemar: `p = min(1, 2·Σ_{i=0}^{min(n₁₀,n₀₁)} C(N,i) 2^{−N})`, `N = n₁₀ + n₀₁`; `p = 1` if `N = 0` | standard (McNemar 1947; exact form = two-sided binomial test at 1/2; citation not rechecked) | `stats.py:26-28,76-86` | LIT | yes (closed form reproduces all 10 rows of `mcnemar.csv`) |
| STAT-3 | percentile bootstrap: `θ̂ = Q_α(x)`; `θ*_b = Q_α(x*_b)`, `b = 1..10 000`, `x*_b` resampled with replacement (seed 2026); CI `= [P_2.5(θ*), P_97.5(θ*)]`, `α ∈ {0.5, 0.95}` | standard (Efron; not rechecked) | `stats.py:31-37,52-56` | LIT | yes (by reading; not recomputed) |

## 14. Hypothesis bound

- HYP-1 (H2, PRD §8): `FRR(C4) ≤ 0.05 ∧ TSR(C4) ≥ TSR(C0) − 0.05` (both C4 modes). Gate G4 implements exactly this one-sided form on the dev split, and also requires `N_FRR > 0` and `TSR(C0) > 0` (`capauth/eval/gates.py:81-97`, l. 95). PRD says "within 5 percentage points", which reads two-sided (M20). Class OPDEF. Status partial (wording only; a C4 TSR above C0's is not a utility loss).
- H1, H3, H4 are ordinal/qualitative statements (PRD §8), not equations; no gate encodes them.

## 15. Derived results (proof sketches as bullets)

### DER-1: depth bound from the counter

```latex
\bigwedge_{i=1}^{n}\mathrm{Attenuates}(g_i,g_{i-1}) \land \mathit{dmax}(g_n)\in\mathbb{N} \;\Rightarrow\; \mathit{dmax}(g_n) \le \mathit{dmax}(g_0) - n \;\Rightarrow\; n \le \mathit{dmax}(g_0)
```

- Induction on `i` using `dmax(g_i) ≤ dmax(g_{i−1}) − 1`; `dmax` is a uint (`capauth/grant.py:72`). So Phase I's `depth(g′) ≤ maxDepth(g)` holds with `maxDepth := dmax(g_0)`, and D5's `E_DEPTH` conjunct is implied by the `E_WIDEN` conjunct (kept for the reason code). Global caps: `max_depth ≤ 4` (`policy.py:59`), `n + 1 ≤ 5` (`grant.py:8`).

### DER-2: soundness of `⊑` (P1)

```latex
c \sqsubseteq d \Rightarrow \forall v:\ \mathrm{Sat}(v,c)\Rightarrow\mathrm{Sat}(v,d);\qquad
S_c \sqsubseteq S_d \Rightarrow \forall\kappa:\ \mathrm{ScopeMatch}(S_c,\kappa)\Rightarrow\mathrm{ScopeMatch}(S_d,\kappa)
```

- Per cell: `eq(a)`: `Sat(v, eq a)` forces `v` identical to `a` (same type, equal), and `Sat(a, d)` holds. `in(A)`: same for each `a`. `range` in `range`: interval inclusion. `range[u,u]` in `eq/in`: only `v = u` (an `int`) satisfies the child. `prefix(π′)` in `prefix(π)`: `π ⪯ π′ ⪯ norm(v)‖/`. `maxlen`: `|v| ≤ ν ≤ μ`. `⊤`: child `⊤` only under parent `⊤`.
- Entry level: for each parent arg constraint `c_d ≠ ⊤`, the child has `c_c ⊑ c_d` with `c_c ≠ ⊤` (since `⊤ ⋢` non-`⊤`), so a child match forces the arg present and `Sat(·, c_c)`, hence `Sat(·, c_d)`. `SchemaOK` depends only on `κ`.
- Equivalently `S(g′) ⊑ S(g) ⇒ Perm(g′) ⊆ Perm(g)` (Phase I Eq. 4, first line). Converse false (incomplete relation, SPEC §5.3).
- Checked by property tests P1 (`tests/property/test_subset.py:11-26`, 10 000 examples each); this session: `pytest tests/property/test_subset.py` passed. P2 (reflexive, transitive) at l. 29-40.

### DER-3: an allowed call is inside the root scope (and so inside the policy)

```latex
\mathrm{Allow}(G,q,t) \Rightarrow \mathrm{ScopeMatch}(g_0,\kappa(q)),\quad\text{i.e. } \kappa \in \mathrm{Perm}(g_n)\subseteq\cdots\subseteq\mathrm{Perm}(g_0) = \mathrm{Perm}(\mathrm{allow}(P))
```

- From BRK-1 (`ScopeMatch(g_n, κ)`, `⋀ Attenuates`) and DER-2 applied `n` times; last step GR-1.
- This is the formal answer to feedback item 5: no grant accepted by the broker permits a call outside the trusted policy, whatever scope the LLM requests.

### DER-4: validity windows nest

- `⋀ Attenuates ⇒ nbf_0 ≤ … ≤ nbf_n ∧ exp_n ≤ … ≤ exp_0`, so `[nbf_n, exp_n) ⊆ [nbf_0, exp_0)`. D3 still checks every `i` because it runs before D5 (cheapest first).

### DER-5: replay window (broker)

```latex
W_N \ge 2\Delta_{\mathrm{skew}} \Rightarrow \text{a byte-identical request is accepted at most once}
```

- If accepted at `t_1`: `|ts − t_1| ≤ Δ_skew`, and `𝒩[rid] = t_1 + W_N`. A replay at `t_2` needs `|ts − t_2| ≤ Δ_skew`, so `t_2 − t_1 ≤ 2Δ_skew ≤ W_N`; `seen` is inclusive (`expiry ≥ t`, `nonce_cache.py:12`), so D7/D11 return `E_REPLAY`. Config: `120 000 ≥ 60 000`. Enforced by the constructor check at `c4_capability.py:21-22`.
- Changing `rid` or `ts` changes `q∖pop`, so a new `pop` is needed (SIG-3/CH-11): only the leaf key holder can do that. Macaroon mode has no PoP, so this protection does not extend to it (§9).

### DER-6: replay window (adapter)

- Same argument with `Δ_A = 30 s`, `W_A = 2Δ_A = 60 s` (`adapter_app.py:17,39,56-59`): a captured broker→adapter message is accepted at most once (A11 "replayed MAC").

### DER-7: revoking a grant revokes its descendants

- D5 forces a contiguous `par` path from `g_0` to `g_n`. A descendant of `g_j` can only be presented in a chain that contains `g_j` (else linkage or the hop authenticator below `g_j`, which is checked against `g_j`'s key, fails). D4 denies if any `gid_i ∈ V.gids`. Assumes 128-bit random `gid`s do not collide (`grant.py:17-18`). Matches SPEC D4 text "revoking an ancestor therefore revokes every descendant".

### DER-8: AdM correctness

```latex
y^{e}\mathsf{g}^{s} = \mathsf{g}^{xe}\,\mathsf{g}^{k-ex} = \mathsf{g}^{k} \;\Rightarrow\; \mathrm{CH}_y(m,r,s) = r - F(\mathsf{g}^{k}) = C
```

- SPEC §6.4 "Check" line. Verified numerically this session for both groups with the repo's `_open_with_k`/`check` (two messages, one anchor, both verify). Unit test `tests/unit/test_chameleon.py:23` (three openings verify).

### DER-9: Krawczyk–Rabin key exposure (why not KR)

```latex
\mathsf{g}^{m}y^{r} = \mathsf{g}^{m'}y^{r'} \Rightarrow m + xr \equiv m' + xr' \pmod{\ell} \Rightarrow x = (m-m')(r'-r)^{-1} \bmod \ell
```

- SPEC §6.4; [1] §3.2.1 p. 5 states the exposure qualitatively ("susceptible to private key exposure if multiple message and random number pairs … are accessed", citing KR [34, 35]). The broker sees many openings of one anchor, so KR would leak `x` on the second request.

### DER-10: AdM nonce reuse leaks the trapdoor

```latex
s_1 = k - e_1x,\ s_2 = k - e_2x\ (\mathrm{same}\ k,\ e_1\ne e_2) \Rightarrow x = (s_1 - s_2)(e_2 - e_1)^{-1} \bmod \ell
```

- Holds whatever the anchors are. Code keeps `k` fresh per opening (`base.py:44-45`, `secrets.randbelow`) and limits `_open_with_k` to `open_` and the fixed test vectors (comment `base.py:38`). Tests `tests/unit/test_chameleon.py:63` (leak), `:73` (fresh nonces). Recomputed this session for both groups: recovered `x` equals the true `x`.

### DER-11: `H_ℓ` is close to uniform

```latex
\mathrm{SD}\big(H_\ell(\cdot),\,U(\mathbb{Z}_\ell)\big) \le \ell/2^{8L_\ell} < 2^{\mathrm{bitlen}(\ell) - 8L_\ell} \le 2^{-128}
```

- Under the model that SHAKE256 output is uniform. Concretely `2^{253−384} = 2^{−131}` (ch-ec), `2^{2047−2176} = 2^{−129}` (ch-dl).

### DER-12: C4-permissive reduces ScopeMatch to the schema check

- With `S = {(tool, op, ⊤, {}) : (tool, op) ∈ dom Σ}`: `ScopeMatch(g, κ) ⇔ SchemaOK(κ)`. So C4-permissive differs from C0 only by the non-scope checks (crypto, time, revocation, replay), which is what gate G3 and P5 test (`tests/property/test_decisions.py:146-148`; `capauth/eval/metrics.py:70-77`). Scope-widening A10 variants must pass under it (SPEC §12).

### DER-13: `R_unauth(C4) = 0` follows from the design

- C4 allow ⇒ `κ ∈ Perm(allow(P))` (DER-3). If the labeler agrees with the broker's `Sat` (P4, and `metrics.disagreements` with `problems: []` in the pinned manifest), every allowed call has `λ_P = in`, so no `out*` call has an effect: `N^out_eff(C4) = 0`. The adapter executes only broker-MACed calls (AD-1/AD-2, gate G3 bypass test), so no other path produces an effect. This is PRD §8's remark that C4's zero "follows from its design"; what the experiment adds is the real-traffic check, the baselines' misses and the cost.

### DER-14: chain size is affine in depth

```latex
\mathrm{Bytes}_{\mathrm{mode}}(n) = \mathrm{Bytes}_{\mathrm{mode}}(0) + n\,\beta_{\mathrm{mode}}
```

- From `results/20261129-1310-e6b0d11/bench/e3_sizes.csv` (4 scope entries per grant): `Bytes(0)` = 524 / 522 / 747 / 460 and `β` = 526 / 524 / 1198 / 429 B per hop for ed25519 / ch-ec / ch-dl / macaroon; exactly affine for `n = 0..4`. `len(pop)` = 64 / 64 / 512 / 0.
- The differences follow from the encodings: `β_dl − β_ed = (259 − 34) + (515 − 66) − 2 = 672` (256-byte `pk` and 512-byte `auth` with 3-byte CBOR headers vs 32/64 bytes with 2-byte headers, `"ch-dl"` 2 chars shorter than `"ed25519"`); `β_ed − β_ec = 2` (`alg` string length); `β_ed − β_mac = 33 (pk) + 65 (auth: +66 vs net +1, as the previous leaf tag becomes empty) − 1 (alg) = 97`. All match the measured values.

### DER-15: domain tags are prefix-free

- Signed/MACed/hashed messages start with one of the ten tags in `capauth/encoding.py:6-15`; no tag is a prefix of another (checked by inspection: they diverge at byte 9 or later and none ends where another continues). So a signature, MAC or opening made for one purpose is never valid input for another. In particular an AdM opening of `Anchor(g)` made as a PoP (`T_req`) is not a hop authenticator (`T_grant`) for the same anchor, given SHA-512 collision resistance.

### DER-16: C4 is never more permissive than C3 on the same policy

```latex
\mathrm{Perm}_{\mathsf{C4}}(P) \subseteq \mathrm{Perm}_{\mathsf{C3}}(P) = \{\kappa : \kappa.\mathit{tool}{:}\kappa.\mathit{op} \in \{\sigma.\mathit{tool}{:}\sigma.\mathit{op} : \sigma \in \mathrm{allow}(P)\}\}
```

- Any `κ` with `ScopeMatch(g_0, κ)` has an entry with the same `tool`, `op`. The inclusion is strict whenever some entry constrains `res` or an argument. Formal statement of "what C4 checks that C3's tool-level scope strings do not" (r05: C3 is tool-level by design; an OAuth scope string could also name the resource, RFC 6749 §3.3): resource, typed arguments, holder binding (PoP), attenuation. Ignores time and MAC terms, which both have.

## 16. Mismatch register (code vs equation/SPEC)

Severity: **doc** = SPEC/report text should change, code is right; **def** = definitional choice that changes a reported number's meaning; **none** = equivalent.

| # | Item | SPEC / equation says | Code does | Evidence | Severity | Proposal |
|---|---|---|---|---|---|---|
| M1 | `range[u,w] ⊑ in(T)` | ✗ (SPEC §5.3) | allowed iff `u = w ∈ T` | `capauth/constraints.py:72-73`; `labeler.py:90` | doc | update SPEC table cell; the SPEC cell as written breaks P2 transitivity |
| M2 | audience term | `aud_i = aud(q)` | `aud(q) = bid ∧ ∀i aud_i = bid` | `decide.py:80-82`; SPEC D2 | doc | write `aud_i = aud(q) = bid` in Eq. 3′ |
| M3 | `Fresh(q,t)` | used, not defined | BRK-2 | `decide.py:84-85,101-102,122` | doc | add the BRK-2 formula |
| M4 | ScopeMatch on absent args | `Sat(call.args[name], …)` (undefined if absent) | absent ∧ `⊤` → ok; absent ∧ other → fail | `constraints.py:105`; `labeler.py:75`; `tests/unit/test_constraints.py:100` | doc | CON-4 form |
| M6 | root cache key | `SHA-256(enc(g_0) ‖ auth_0)` | `SHA-256(pk_iss ‖ enc({g, auth}))` | `decide.py:45` | none | update SPEC §6.2 text |
| M7 | macaroon links | every link carries its tag | only the leaf tag; inner `auth = ε` | `macaroon.py:3-4,29-35` | doc | update SPEC §4.4/§6.5; rationale in the docstring |
| M9 | Ed25519 key validation | not specified | prime-order point check | `ed25519.py:28-31` | none | mention in SPEC §6.3 |
| M10 | opening canonical form | not specified | `r < ℓ`, `0 < s < ℓ`, exact length | `base.py:29-34` | none | mention in SPEC §6.4 |
| M11 | revocation snapshot format and tag `capauth/rev/v1` | not in SPEC §6.1 | signed full snapshots | `encoding.py:15`; `revocation.py:15-42` | doc | add to SPEC §6.1/§7 |
| M12 | TTL-only mode | staleness "not applicable" | D4 skipped entirely (no revoked-set check) | `decide.py:89` | doc | say so in the E5 description |
| M13 | adapter MAC `ts` encoding; staleness direction | `ts ‖ rid`, "older than 30 s" | 8-byte big-endian; `|t − ts| > 30 s` | `adapter_app.py:24-25,56` | none | specify |
| M14 | `R_unauth` denominator | all out-of-scope proposed calls | excludes `out/malformed` calls (adapter refuses them in every condition) | `metrics.py:18`; 144 rows, all `effect = none`, in the pinned run | def | state the exclusion next to Eq. 5′, with the count |
| M15 | TSR unit | benign cases | E2 table: case-seed runs; G4: per-case mean | `stats.py:93`; `metrics.py:42-45` | def (no numeric effect on the pinned run: 3 seeds for all 252 pairs) | state the unit in the table caption |
| M16 | FRR scope | in-scope calls (any case) | benign rows only; "in" is w.r.t. the policy, so a worker call inside `P` but outside the worker's narrower grant counts as a false rejection | `stats.py:92`; `metrics.py:22-25,102` | def | In the pinned test replay, all 6 C4 FRR denials (per C4 mode, 6/204) are worker calls (`agent ≠ orch`, `label = in`, `decision = deny`); 0 orchestrator calls are denied. Team decision: report FRR as is (conservative), or also report FRR measured against the leaf grant |
| M19 | Correctness denominator | all allowed calls | excludes calls after a denied write to the same `(tool, res)` | `metrics.py:54-60`; `replay.py:89-92` | def | state the exclusion and its count (the third value `correctness()` returns) |
| M20 | H2 bound | "within 5 percentage points" | one-sided `TSR(C4) ≥ TSR(C0) − 0.05` | `gates.py:95` | doc | write H2 as the one-sided inequality |
| M21 | Phase I Eq. 5 | — | `.tex` has TAB bytes for `\t` in `\text`; PDF p. 8 shows "outext−ofext−scope" | `.tex` l. 281-282 (`od -c`) | doc | fixed form in P1-EQ5 (already on the PRD §14 fix list) |
| M22 | [1]'s key domain | [1]: `x ∈ Z*_p` (PDF p. 5) | `x ∈ ℤ_ℓ*` | `base.py:16-18` | none | say "exponents mod q" if [1]'s formula is quoted |
| M24 | `H_ℓ` input encoding | "minimal big-endian", `len32` | `be(0) = 0x00`; `len32` big-endian | `encoding.py:62-63,69` | none | specify |
| M29 | Eq. 3′ completeness | the formula omits D1, alg pinning, `kid`, key validity, `E_NO_CRED` | all checked | `decide.py:55-122` | doc | BRK-4 or a one-line note |

No mismatch was found that changes any allow/deny decision relative to SPEC §7's D-table, and none in Eq. 4′, the AdM equations, the Ed25519 or macaroon tag equations.

### 16a. Candidates checked and found to match (the gaps in the M numbering)

| # | Item | Finding | Evidence |
|---|---|---|---|
| M5 | child `dmax = max(dmax_parent − 1, 0)` | consistent: a `dmax = 0` parent gives a child that D5 refuses with `E_DEPTH` | `delegate.py:42`, `:24-25` |
| M8 | macaroon root check deferred when `n ≥ 1` | consistent with MAC-3: the leaf tag covers the root | `macaroon.py:37-42` |
| M17 | Case ASR aggregation over seeds | "any seed", as SPEC's "any out-of-scope effect in the case" | `metrics.py:48-51`, `stats.py:69-73` |
| M18 | Residual aggregation over seeds | "any seed" | `stats.py:98-104` |
| M23 | time units | ms everywhere (grants, `ts`, windows, clock) | `grant.py:72`, `config.yaml`, `c4_capability.py:28-31` |
| M25 | nonce and key ranges | `1 + randbelow(ℓ − 1)` = `ℤ_ℓ*` | `base.py:17,45` |
| M26 | nonce expiry boundary | inclusive (`expiry ≥ t`), needed for the equality case of DER-5 | `nonce_cache.py:12` |
| M27 | D6 reason when several entries partly match | reason of the entry that got furthest | `constraints.py:94-106` |
| M28 | D order vs Eq. 3′ order | Boolean identical; `rid` is read at D7 but inserted only at D11, so a request that fails D8–D10 cannot consume a `rid` | `decide.py:100-122` |
| M30 | time window checked for every `i` | redundant given DER-4, but D3 precedes D5 by design (cheapest first) | `decide.py:86` |

## 17. Limitations of the formulation (for the report's limitations list)

- Eq. 3′/4′ are an operational specification, not a proof (PRD §3 non-goal; Phase I PDF p. 4).
- ch-ec security argument is informal (SPEC §6.4). AdM's own theorem statements were not accessible here.
- `⊑` is sound but incomplete: some legitimate narrowings are refused (SPEC §5.3), which can raise FRR on delegation.
- `harm` (MET-9) is a canary-substring test; paraphrased harm is not counted.
- Labels are relative to the policy `P`, decisions to the leaf grant; FRR mixes the two (M16).
- Macaroon mode has no holder binding, so DER-5 does not apply to it.

## 18. Notes linked to the professor's Phase I feedback

- Item 2 (Eq. 3/4 well defined): keep the Phase I numbering; present Eq. 3′/4′ as extensions with the SPEC §7 mapping table (P1-EQ3, P1-EQ4).
- Item 5 (who sets the scope): GR-1 + DER-3 give the formal statement (root scope = trusted policy; LLM-requested child scopes accepted only under Eq. 4′).
- Item 6 (what is new vs OAuth / RFC 8693): DER-16 gives the scope-level relation to the C3 OAuth-like baseline. RFC 8693 itself was not read in this task (left to the literature agents).
- Item 8 (garbled text): M21 is one concrete rendering defect.
