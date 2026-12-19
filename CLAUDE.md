# PoE2 assistant

Helps the user play Path of Exile 2: build numbers, trade searches, build comparisons.

- Current character: `jonathan` (JonathanDrakeShadow, Assassin, Lightning Arrow bow), saved in `builds/jonathan.txt`.
- The command is `.venv/bin/poe2`; run `./setup.sh` once after cloning.
- Use the project skills: `poe2-pob` (numbers), `poe2-trade` (prices and upgrades), `poe2-ninja-builds` (other players' builds), `poe2-buildcraft` (advice), `poe2-mechanics` (rules), `poe2db-lookup` (game data).
- The user wants a balance of map-clear speed and boss speed, without losing survivability. Give all three when recommending anything.
- PoE1 and Early Access information is often wrong for 1.0. Check a source's date against the current patch.
- Respect the trade site's rate limits. Never ask for or store login cookies.
- Tests: `.venv/bin/python -m unittest discover -s tests`
