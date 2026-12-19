---
name: poe2-ninja-builds
description: Use when the user wants to browse or search Path of Exile 2 builds on poe.ninja, see what is popular, compare their character with others, refresh their own saved character, or get a Path of Building code from a poe.ninja page. Drives Claude in Chrome.
---

# Builds from poe.ninja

poe.ninja's builds API is off-limits to tools, so browse the site in Chrome the way a person would: open pages when asked, a handful of characters at a time, no crawling, no calling its internal endpoints. If a Cloudflare check appears, ask the user to complete it.

## Before you start

Chrome must run in X11 mode or copied codes never reach the clipboard:

```
ps -eo args | grep -E '[/]chrome( |$)' | grep -v -- '--type='
```

Look for `--ozone-platform=x11`. If it is missing, ask the user to quit Chrome fully and reopen it from the launcher. Copying replaces whatever is on their clipboard.

## Find builds

- Filtered link: `https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Assassin&skills=Lightning+Arrow`
- Reading the page text gives name, level, life, ES, EHP and DPS per character.
- The user's own page: `https://poe.ninja/poe2/profile/prompath-9485/conquerorsofwraeclast/character/JonathanDrakeShadow`. Check "Last fetched"; the user can press "Refresh character" after changing gear.

## Save a build

1. Click the character's name, wait until the title shows that character, and take a screenshot.
2. Click the clipboard icon right of the "Import code for Path of Building" box. The icon beside the account name copies the name instead. Its position moves between pages, so use the screenshot each time.
3. `.venv/bin/poe2 save <name>`. It only accepts a real PoB code, and refuses one identical to another saved build, which means the copy did not happen.
4. Use "Back to search" and find the next link again, because old references stop working.
5. Close the tab when done.

## Compare

`.venv/bin/poe2 calc jonathan leon_la noire_shadow --table`. Then explain the gaps:

- Level and passive points first: a level 92 build is not a fair target for level 73.
- Support gems, weapon, jewels, ascendancy and Prospero's Coins.
- Which differences are cheap (resistances, movement speed, empty jewel sockets) and which are expensive uniques. Price those with `poe2-trade`.
- The highest DPS is often fragile. Show EHP next to it.
