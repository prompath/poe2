---
name: poe2-buildcraft
description: Use when helping a Path of Exile 2 player plan a new build, evaluate or debug an existing one, improve damage/defence/gear, choose an ascendancy or league starter, decide when to respec, or compare their character against poe.ninja / guide builds. Practical build-making workflow, checklists, gearing priorities and the current meta. For formulas and mechanics detail, use the `poe2-mechanics` skill; for exact game data, use poe2db-lookup.
---

# PoE2 buildcraft

> **Date-checked patch: 1.0.0c Hotfix 5 (2026-12-18 03:00 UTC), checked 2026-12-19.** Latest per cfnboost hotfix log (https://cfnboost.com/blog/path-of-exile-2/guides/poe-2-1-0-patch-notes) and poe2db (newest page `Version_1.0.0C`; `1.0.0D`/`1.0.1` 404). Official notes live at https://pathofexile2.com/community/patch-notes (JS-rendered; WebFetch gets nothing).

**Patch context:** PoE2 **1.0.0c**, the full release. League: **Conquerors of Wraeclast** (SC, HC, SSF, HC SSF), launched **2026-12-11**. 1.0 added Duelist (Knight, Master at Arms) and Shadow (Assassin, Infiltrator), reworked crit (most tree crit chance removed), raised poison/ignite/bleed baselines, and moved charms to 6 slots.
Sources: poe2db.tw home shows "Version 1.0.0C" (https://poe2db.tw/us/), 1.0 notes summary (https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-patch-notes-the-biggest-changes), official thread pointing to the PoE2 patch-notes forum (https://www.pathofexile.com/forum/view-thread/4023062), hotfix timeline incl. 1.0.0c on Dec 17 (https://arpgmeta.com/poe-2-builds-tier-list/).
**Before advising, check whether a newer patch exists:** fetch `https://poe2db.tw/us/` (top news entry) and `https://poe2db.tw/us/Version_<x>`. If newer than 1.0.0c, re-verify meta and any numbers below.

## Source dates vs current patch (do this every time you use web info)

Much PoE2 content online is from Early Access (0.1-0.5.x) and is wrong for 1.0+.
1. Find the current patch first: poe2db.tw home + `/us/Version_<x>` pages, or a hotfix log (cfnboost above). Official forum: https://pathofexile2.com/community/patch-notes (needs a browser).
2. For every guide, tier list, meta stat or Reddit post, find its "Updated"/posted date and patch tag. Maxroll shows both per guide.
3. Prefer sources dated after the current patch. If a source predates it: check that patch's notes (poe2db `/us/Version_<x>`, plus version-history blocks on the gem/item/node page) for changes to that claim, then either update the claim or tag it **"(source predates <patch>; verify)"**.
4. Anything from before 1.0.0 (2026-12-11) is presumed stale for classes, tree, crit, ailments, uniques. In this skill such sources are tagged "(predates 1.0; verify)".
5. Meta/popularity data older than ~2 weeks or one patch: say so and recommend checking poe.ninja live.

## Which file to read

| Need | File |
|---|---|
| Damage scaling + defence checklists with target numbers | `references/checklists.md` |
| Slot-by-slot gear priorities, archetype differences, budget tiers, trade | `references/gearing.md` |
| What is popular/strong right now (date-stamped) | `references/meta-1.0.0c.md` |
| Reading and comparing a poe.ninja character / PoB | `references/poe-ninja.md` |
| Exact gem/item/mod/passive data | `poe2db-lookup` skill |
| Real numbers for a build, or testing an item | `poe2-pob` skill |
| Prices and finding upgrades | `poe2-trade` skill |
| Collecting other players' builds | `poe2-ninja-builds` skill |

## The build-making process players actually use

Synthesised from expcarry's create-your-own-build guide (https://expcarry.com/path-of-exile-2-create-your-own-build-guide, written for 0.5.5b - predates 1.0; process is generic, specifics verified against 1.0 sources below), Maxroll guide structure (https://maxroll.gg/poe2/build-guides) and community advice.

1. **Pick one engine.** A main skill, ascendancy mechanic, unique interaction, minion or trigger that works without several rare pieces. Write it as one testable sentence ("Cyclone Master at Arms scaling physical hits with a two-hand sword").
2. **Read the skill's tags and requirements** on poe2db (`/us/<Skill>`): weapon type, attribute, cost, cooldown, what the Level Effect table scales. Spells mostly scale from gem level; attacks from weapon base damage.
3. **Pick ONE damage method**: hits, crit hits, ailment (ignite/poison/bleed), DoT, minions, totems, triggers. Mixing two unrelated ones is the #1 homebrew mistake.
4. **Find the scaling stat** - the stat that multiplies the engine: weapon phys/ele DPS (attacks), +skill levels (spells, minions), ailment magnitude/duration (ailment), a stacked attribute (e.g. Int for Hand of Wisdom and Action builds per Maxroll LA Deadeye). Every gear slot and tree cluster should feed it.
5. **Pick the ascendancy** for what its nodes add to the engine and how cheap the tree path is, not popularity. Read the nodes on `poe2db.tw/us/<Ascendancy>`.
6. **Plan defence layers in parallel, not after**: capped resists + one primary layer (armour, evasion, ES, block, or hybrid matched to class/bases/ascendancy) + recovery + ailment/stun answers. See `references/checklists.md`.
7. **Build the skill package**: main clear, single-target, movement, a defensive/utility skill, spirit (heralds, auras, persistent minions). Supports in three groups: mandatory for the engine, damage multipliers, comfort. Check you cannot socket two supports of the same category in one skill (poe2db shows the category).
8. **Plan the tree**: mark destinations (key notables/keystones), count path cost, check jewel sockets (63 total in 1.0, moved off attribute highways per poe-vault). Use Weapon Set points for swap-specific nodes.
9. **Make two versions**: a leveling setup that works with campaign drops, and an endgame setup. Maxroll guides use Early / Mid / Late / Min-Max (or Aspirational) gear tiers.
10. **Test one change at a time**; fix the biggest bottleneck next (usually: dying > can't kill bosses > slow clear).
11. **Re-audit after every patch, gear swap or skill swap**: attributes (supports turn off if requirements drop), resists, spirit, mana sustain.

### Leveling vs endgame, and when to respec

| Situation | Practice |
|---|---|
| Campaign | Use a strong leveling skill even if endgame skill differs (Maxroll has dedicated "Leveling" guides, e.g. LA Deadeye Leveling, Dagger Shadow Leveling). Priority on gear: movement speed boots, resists, life, then damage (spell: +skill levels; attack: weapon) per Maxroll 1.0 guides (2026-12-18). |
| Campaign respec | Gold respec is cheap early; respec when you switch to the endgame skill (typically once ascended / entering maps). Don't respec piecemeal while learning the tree. |
| Mapping start | Swap to endgame tree; first priorities: cap resists, enough life/ES pool, mana sustain, movement speed. |
| Respec signal | You are re-buying around a missing piece (no weapon base for your skill, a nerf hit your engine, or a key unique is unaffordable) - change one layer, not the whole build. |
| After a patch | Existing characters got a free passive refund at 1.0 (poe-vault). Check poe2db version history on your skill and keystones. |

## Evaluate an existing build (debug order)

1. **Deaths first**: what killed them? Use the in-game **Death Recap** (new in 1.0, per games.gg patch summary https://games.gg/news/path-of-exile-2-1-0-patch-notes/). One-shot -> max hit / pool / phys mitigation; slow death -> recovery; ailment -> ailment answer.
2. Resists capped (fire/cold/light 75%, chaos per target)? Overcapped enough for curses/exposure?
3. Pool and primary layer vs the checklist targets.
4. Damage: is every stat on the tree/gear feeding the one damage method? Is there a "more" multiplier from supports/ascendancy? Enemy-side debuffs (exposure, armour break, curses, wither)?
5. Mana/resource sustain after attack/cast-speed increases.
6. Gear: weakest slot first (weapon for attacks; +levels for spells/minions).
7. Compare against 5-10 similar characters on poe.ninja at the same level (see `references/poe-ninja.md`).

## Common mistakes guides warn about

| Mistake | Fix | Source |
|---|---|---|
| Scaling several unrelated damage types/methods | Choose one; respec stray nodes | expcarry (predates 1.0); mein-mmo (https://mein-mmo.de/en/12-mistakes-in-path-of-exile-2-that-you-should-avoid-as-a-newcomer,1523931/2, predates 1.0) - generic, still valid |
| Ignoring resistances; resist holes after a damage upgrade | Re-check sheet after every swap; keep overcap | Maxroll defence guide (https://maxroll.gg/poe2/getting-started/defence-guide) |
| Postponing defence until after damage | Plan defence in step 6 | expcarry |
| Weak weapon base, buying minor damage elsewhere | Attack builds upgrade the weapon first ("Your Bow is everything" - Maxroll LA Deadeye) | https://maxroll.gg/poe2/build-guides/lightning-arrow-deadeye |
| Building around one expensive unique with no leveling plan | Have a rare-gear version | expcarry |
| Taking a keystone without pricing its drawback and path | Count points and downside | expcarry |
| Attribute requirements break supports after a swap | Check attributes after every swap | expcarry |
| Trusting tooltip / PoB DPS that ignores uptime, boss behaviour, survival | Test sustained single target on a durable boss | expcarry |
| Copying an outdated guide after a patch | Check guide's "Updated" date and patch tag; 0.5.x guides are pre-1.0 | Maxroll guide list shows patch per guide |
| Copying an endgame build too early in the campaign | Use leveling guide, transition at maps | sportskeeda rookie mistakes (https://www.sportskeeda.com/mmo/path-exile-2-poe2-mistakes-to-avoid, predates 1.0) |
| Picking a class for popularity | Pick for mechanics and path cost | expcarry |

## Answering style

- State patch + date when quoting meta or numbers; mark anything from before 1.0 as possibly stale.
- Prefer concrete next actions ("buy a ring with T3+ life and 30% fire res; that fixes your cap") over theory.
- Verify any number you quote (gem values, mod tiers, node text) with `poe2db-lookup` before presenting it.
- For "why" questions about mechanics (armour formula, ailment math, stun), defer to the `poe2-mechanics` skill.
