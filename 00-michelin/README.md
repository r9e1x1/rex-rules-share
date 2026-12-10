# 00 — Michelin

**What it does:** Ten stages every build goes through, from "does it need building" to "did it keep working". Each stage names the skill or check that runs it.

**What goes in it:** A `README.md` with the stages, a `proposals/` folder of dated plans, and a `builds/` folder with one folder per build: its spec, its expected results and its step file.

**Why this folder has only a README:** my builds are my employer's projects, and their specs name clients and systems.

**Example (made up):**

```text
M01 Need it?      /ponytail
M02 Grill        /grill-me
M03 Spec         /to-spec
M04 Steps        /to-tickets
M05 Test first   expected results, locked before the build
M06 Build        one step per session
M07 Blast radius /blast-radius
M08 Review       a person reads the diff
M09 Ship         merge, then check it live
M10 Maintain     /maintainer
```

**How to fill yours:** write down the stages your last three builds actually went through. Name the one you skipped that cost you the most. That is your first stage.
