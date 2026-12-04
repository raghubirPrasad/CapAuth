> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# hardy1988confused: The Confused Deputy

## Bibliographic data (verified)
- Norm Hardy. "The Confused Deputy". ACM SIGOPS Operating Systems Review 22(4):36-38, October 1988. ACM. DOI 10.1145/54289.871709.
- Evidence: Crossref record for DOI 10.1145/54289.871709 (queried 2026-12-04).
- Full text: INACCESSIBLE here. ACM DL PDF returned HTTP 403; Hardy's own site (cap-lore.com) failed with a TLS certificate error (2026-12-04). Not archived. The long title "(or why capabilities might have been invented)" is commonly used but UNVERIFIED here.

## What could be verified, and from where
- Secondary retelling in Miller, Yee, Shapiro (2003), pp. 11-12 "Avoiding Confused Deputy Problems" (citing Hardy as [10]): a deputy is a program managing authorities from multiple sources; a confused deputy is "manipulated into wielding its authority inappropriately"; classic story: a compiler holds write access to a billing file BILL; the user names BILL as the debug-output file; the compiler overwrites billing data. Miller et al. diagnose ambient authority (Property D) and designation without authority (Property A) as the enabling conditions. See `miller2003capability.md`.
- Problem/threat model/mechanism as stated by Hardy himself: UNVERIFIED (primary text not read).

## Relationship to CapAuth
- An LLM agent with tool access is a deputy: it holds authority from the principal (the grant) and receives designations (paths, recipients, keys) from untrusted text (documents, injected task text). This maps directly onto SPEC §2's untrusted inputs ("the LLM's outputs", "every retrieved document").
- What CapAuth does about it (with pointers):
  - narrows the deputy's authority to the task policy (SPEC §4.1, §5; D6), so a confused call outside scope is denied (`E_RES`, `E_ARG`, …);
  - does not distinguish, within scope, a designation that came from the user from one that came from a document. The runtime attaches the same leaf grant to every call the model proposes (`capauth/agent/runtime.py:64` `wrap(call, cred, ...)`), so from the model's side authority is ambient in Miller et al.'s sense (Property D). In-scope misuse is therefore residual risk, measured in E7 and declared out of scope (SPEC §2 "harmful actions that are inside the granted scope").
- This gives a precise, citable way to state E7: CapAuth reduces the confused deputy's authority but does not remove the confusion. The professor's "taint-aware arguments" direction is exactly the missing piece (designation provenance). Proposal for the team: frame E7 with Hardy + Miller et al. in the discussion section; do not claim CapAuth solves confused deputies.
