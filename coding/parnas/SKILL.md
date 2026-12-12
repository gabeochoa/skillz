---
name: parnas
description: "Decompose or review modules by information hiding: each module hides one design decision likely to change, instead of one step in a flowchart. Use for /parnas, 'parnas this', 'how should I split this up', or reviewing module boundaries before interfaces lock."
disable-model-invocation: true
---

# Parnas

Cut a system into modules by what each module hides, not by the order work
flows through it. Distilled from D. L. Parnas, "On the Criteria To Be Used in
Decomposing Systems into Modules", Communications of the ACM, December 1972.
His test case is a KWIC index (every circular shift of every line,
alphabetised) built two ways; the paper is short and worth reading whole.

Companion to `architect`. Architect sketches the shape. Parnas grades where
the lines were drawn.

## The one idea

The usual decomposition follows the flowchart: one module per processing
step (input, transform, sort, output). It feels obvious and it is almost
always wrong, because the interfaces between steps end up being the shared
design decisions themselves: the storage layout, the packing, the table
formats, the decision to compute now instead of later. When one of those
decisions changes, and they are exactly the decisions most likely to change,
every module changes with it.

The other decomposition starts from a list of difficult design decisions, or
decisions likely to change, and gives each module one of them to hide. The
module's interface is chosen to reveal as little as possible about that
decision. Modules stop corresponding to steps in time. A storage module gets
used by almost every action in the system, and that is fine.

A module, in this sense, is a responsibility assignment, not a subroutine.
The runnable code may end up identical either way. What differs is the work
assignments, the interfaces, and how expensive the next change is.

## Steps

1. **List the decisions likely to change.** Do this before drawing any box.
   Storage and whether everything stays in memory, in what layout and
   packing. Input and output formats. Eager versus lazy, and when work is
   scheduled. Materialised data versus computed on demand. The wire format,
   the schema, the character encoding, the sort order, the calling
   convention, the error spellings. If you cannot name five, you do not
   understand the system yet; go read more of it.

2. **Give every module a secret.** For each module, write one sentence:
   "This module hides X." X must come from the list in step 1. "This module
   hides step 3 of the pipeline" fails. So does a module with two unrelated
   secrets, and a secret shared by two modules. Renaming a flowchart box
   does not give it a secret.

3. **Audit each interface for leaks.** An interface leaks when it states a
   fact about the secret. Look for: exposed layouts, offsets, and internal
   identifiers; a promised order callers never needed; timing promises (this
   is ready when that returns, this runs before that); codes, orderings, and
   tables defined in the interface instead of behind it; the caller building
   the callee's arguments in the callee's own format. Each leaked fact is a
   future change that will touch every caller. Price it or hide it.

4. **Trace the changes.** Take three to five plausible changes from step 1
   and walk each one through the decomposition, counting the modules that
   must change. A good cutting confines each change to one module, the one
   whose secret it is. A change that lands everywhere is the decomposition
   telling you it was drawn from a flowchart. Show the table; it is the
   whole argument.

5. **Say less in the interface.** Where a leak is found, prefer the weaker
   promise. Parnas's own example: his circular-shift module prescribed the
   order of the shifts when callers only needed three weaker facts (every
   shift exists, none appears twice, and given a shift you can find its
   original line). The extra promise silently ruled out a better
   implementation. He calls that a design error, his own. Every fact an
   interface guarantees is a class of implementations you can no longer
   build without renegotiating.

6. **Check the uses hierarchy, separately.** List who depends on whom. If
   the relation is a partial order, upper levels can be cut off and lower
   levels reused in a new system. Upward edges (a low module calling into a
   high one, callbacks that invert the order without saying so) destroy
   that. Grade hierarchy and hiding as two different properties: a system
   can have either without the other, and you want both.

7. **Handle the efficiency objection honestly.** Implemented as literal
   procedure calls everywhere, a hiding-based decomposition can be slower:
   control switches between modules far more often than between pipeline
   stages. The answer is not to abandon the boundary. It is to write the
   code as if calling the abstract functions and let the implementation
   inline, generate, or specialise across the boundary where a profile says
   it matters. Keep the decomposition in the design even when the shipped
   code is assembled across it. If you give up a hiding boundary for speed,
   say so, name the measurement, and name which future change just got
   expensive.

## Five things to always hide

From the paper, still a good checklist:

1. A data structure, its internal linkings, and its accessing and modifying
   procedures belong to a single module. Never share the structure itself.
2. The sequence needed to call a routine belongs with the routine. Callers
   should not assemble arguments in a format only the callee understands.
3. The formats of control blocks, queue entries, messages, and records that
   pass between parts of the system. These change constantly under
   evolution; making one the interface is the most expensive common mistake.
4. Character codes, orderings, collations, and similar tables.
5. The sequence in which items are processed, as far as practical. Order in
   time is a decision, not a structure.

## Smells

- Packages or types named after phases: `Input`, `Process`, `Output`,
  `Setup`, `ThenLoad`. Time order has been promoted into architecture.
- An interface document that is mostly pictures of memory or record
  layouts. The layout is the interface, which means nothing is hidden.
- Two modules that can only be understood together. Comprehensibility one
  module at a time is a promised benefit of modularisation; if you do not
  have it, the cutting is wrong somewhere between them.
- A shared schema, table, or config format read directly by many modules.
  That is one secret with many owners, which is no owners.
- Tests that assert on internal representation (stored order, packed form,
  generated ids) through a public interface. The test suite has become one
  more caller locked to the secret.
- "We will clean up the boundary later." Interfaces are the part that gets
  harder to change every day they are in use. Later is the expensive time.

## What to hand back

- **The likely-change list.** The decisions from step 1, each with the
  reason it might change.
- **Secrets.** One line per module: what it hides. Flag any module whose
  secret is a processing step, any secret with two owners, any listed
  decision with no owner.
- **Leaks.** Each interface fact that reveals a secret, with the file and
  line, and the weaker promise that would hide it.
- **Change traces.** A small table: change by module, marking which modules
  must change. Call out every row that touches more than one.
- **Uses order.** Who depends on whom, any upward edges, and whether the
  lower levels could be lifted out and reused.
- **Verdict.** Keep the cutting, or re-cut, naming the smallest set of
  interface changes that buys the most confinement. Order them cheapest
  first.

Cite real code. A decomposition opinion without a change trace is taste,
and taste is not evidence.

**Reply:** the likely-change list, one secret per module, the leaks, the
change-trace table, and the verdict.
