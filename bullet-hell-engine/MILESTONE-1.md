# Section 1. Task Description

**Milestone 1: Integer maths, arena, GML port and browser build**

## 1. Background

The game needed an exact battle engine.
Whole numbers decided every tick.
Patterns and inputs decided everything.
The clock decided nothing.

## 2. What we got done

- Integer maths and seeded random numbers landed first. `bhe/fixed.py` holds the maths.
- The recipe loader landed next. It read fixed and aimed patterns. `patterns/m1.json` holds them.
- The arena landed after that. Half unit remainders fixed early hits.
- Recording, a window and command line tools landed next.
- `README.md` and a porting guide landed next.
- One parity test allowed one close call. It applied when the game was absent.
- The GML port landed next. Its check project played fixed vectors.
- The browser build landed next. Real game dodges replayed in Python.
- Page fixes followed then. Solid hit boxes stayed visible. The panel fit changed too.
- Wording of parity limits changed twice.
- Aimed shots were fixed then. Centre aim replaced corner aim. Fan followed spread. The owner chose this fix.
- Later work added curve, accel, wobble and jitter. Bands and speed multipliers joined. Proof tools landed. The installer landed. `share.py` landed then.
- PC notes for Claude landed last. Windows fixes landed with them.

## 3. Carried over to the next milestone

- Smarter bullets came next in Milestone 2.
- `REBUILD.md` became the rebuild record.
- Full fight play came later still.

# Section 2. How we judged that the task was complete

**Question**

Was the maths whole and exact?

**How we judged it**

Tests covered each fixed rule.

**How you can check**

Run `tests/test_fixed.py` from the engine root.

---

**Question**

Did the recipe loader refuse bad fields by name?

**How we judged it**

Tests covered each stated refusal.

**How you can check**

Run `tests/test_recipe.py` from the engine root.

---

**Question**

Did the GML port match Python?

**How we judged it**

Parity tests compared both sides.

**How you can check**

Run `tests/test_gml_parity.py` from the engine root.

---

**Question**

Did browser dodges replay in Python?

**How we judged it**

Real game dodges replayed in Python.

**How you can check**

Run `tests/test_web.py` from the engine root.
