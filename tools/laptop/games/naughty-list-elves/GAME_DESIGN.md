# Naughty List Elves: game design

Design doc for laptop Claude. Read `tools/laptop/GAME_DEV.md` first and follow it: build **one
feature at a time**, test it in Play mode, then the next. Copy this file into the game's folder as
`GAME_DESIGN.md`, and keep `GAME.md` (progress, bugs, decisions) next to it.

---

## 1. The pitch

You wake up in Santa's workshop with a pointy hat on your head and no memory. Everyone thinks you're
a new elf. You work the toy line, fix broken machines and run errands for Santa, and each job turns
up a clue that you're not an elf at all. **You're an alien who crash-landed from a UFO.** The end
goal: find all the UFO parts, rebuild your ship and fly home.

**Core loop (2 sentences):**
Make toys on the workshop line to earn coins and upgrade your stations. Coins and levels unlock
story tasks (repairs, cleaning, errands); each task gives a reward plus one piece of the
"who am I?" puzzle and one UFO part.

**Design rules:**
- It's a **simulator first**. The story is light and only told through clues, objects and short
  lines from NPCs. No long cutscenes and no reading walls of text.
- The player **figures it out themselves**. Never say "you're an alien" until the very end.
  Each clue is a hint; together they make it obvious.
- Kid-safe, funny, cozy. No scary aliens, no violence.

---

## 2. Story: the clue trail

The player's character has hidden alien traits the game reveals slowly. Each required task gives
one **clue** (shown in a Clue Journal UI as a sketch + one line) and, from chapter 2 on, one
**UFO part**.

| # | Clue (what the player finds or notices) | Journal line |
|---|---|---|
| 1 | Intro: you wake up in a snowbank next to a scorch mark. An elf says "Oh! The new hire!" and hands you a hat. | "Why was I in a crater?" |
| 2 | While cleaning the basement, the dust you sweep reveals a strange glowing footprint. Yours fit it. | "These footprints are mine. But they glow." |
| 3 | Fixing the paint machine: the colour scanner says your skin is "colour: UNKNOWN". | "The machine can't read my colour." |
| 4 | Fixing the conveyor: a weird metal part is stuck in the gears. It hums when you hold it. | UFO part 1 found. |
| 5 | Fixing the elevator: the lift's weight sensor reads you as "0 kg". | "I don't weigh anything?" |
| 6 | In town (in disguise): a kid points and says "Mom, that elf has antennas!" Your hat had slipped. | "...antennas?" |
| 7 | The snow-globe machine shows a tiny UFO inside one globe instead of a house. | "That's... my ship?" |
| 8 | Santa's radio picks up beeps that only you understand: "Come home." | "Someone is calling me." |
| 9 | Basement level 2: a locked crate labelled "DO NOT OPEN - ROSWELL POLE DIV." holds the UFO's engine. | UFO part found. |
| 10 | The mirror in the break room: with the hat off, your reflection is green. | "I'm not an elf." (reveal) |
| Final | Rebuild the UFO in the workshop yard and launch. Santa waves: "Knew it the whole time. Come back next Christmas." | Ending. |

**UFO parts (6):** Hull Plate, Gyro Core, Antenna Dish, Power Cell, Engine, Navigation Crystal.
Each is the reward of one required task (see section 5). The UFO frame sits in the yard from the
start, covered by a tarp; each part you add shows on it.

---

## 3. Places

| Area | What's there | Unlocks |
|---|---|---|
| **Workshop floor** | The toy production line (section 4), Santa's desk, task board | Start |
| **Basement** | Dusty storage, boiler, crates; level 2 below a locked hatch | Chapter 1 |
| **Paint room** | The paint machine (steam pipes + colour tanks) | Chapter 1 |
| **Elevator shaft** | Lift to the upper floor and the roof | Chapter 2 |
| **Upper floor** | Wrapping hall, snow-globe lab, Santa's office | Chapter 2 |
| **Roof / sleigh deck** | The sleigh, reindeer, launch rails | Chapter 2 |
| **Town** | Shops, kids, the toy store, the post office | Chapter 3 (needs disguise) |
| **Yard** | Tarp-covered UFO frame | Visible from start, usable in chapter 4 |

Reuse one cozy style everywhere: warm wood, brass pipes, copper gears, red and green, soft lamp light,
snow outside. Steampunk = brass, copper, gauges, valves, steam puffs.

---

## 4. The toy production line

Today: **carve → paint → wrap → load in the sack on the sleigh.** New stations go in between, each
a short minigame (5-15 s) with a **sound + shake + pop-up** on every action. Stations are added and
upgraded over time, so the line keeps growing.

| # | Station | Type | Minigame | Breaks into (repair task) |
|---|---|---|---|---|
| 1 | **Carving bench** (existing) | Wood | Click/tap to carve on rhythm | - |
| 2 | **Steam press** (new) | Steampunk | Hold to build pressure, release in the green zone of a gauge | Pressure leak: patch 3 pipes |
| 3 | **Gear assembler** (new) | Steampunk | Drag 3-5 gears onto pegs so they mesh and turn | Jammed gears: pull out the stuck part (clue 4) |
| 4 | **Circuit table** (new) | Tech | Connect matching coloured wires (pipe-connect puzzle) | Short circuit: reconnect the fuse box |
| 5 | **Paint machine** (existing, upgraded) | Steampunk | Pick the colour the order card shows; pull the lever at the right time | Colour tanks empty + scanner broken (clue 3) |
| 6 | **Battery charger** (new) | Tech | Wind a crank; fill the meter without overcharging | Coil burnt out |
| 7 | **Quality scanner** (new) | Tech | A toy rolls past; tap "good" or "fix" (spot the defect) | Lens fogged: clean it |
| 8 | **Snow-globe filler** (new, upper floor) | Steampunk | Fill water, drop snow, seal: three quick timings | Glass cracked (clue 7) |
| 9 | **Wrapping station** (existing) | Paper | Fold-and-tape timing | Tape jam |
| 10 | **Gift tube** (new) | Steampunk | Pneumatic tube shoots gifts to the roof; aim the valve | Tube clogged |
| 11 | **Sleigh loader** (existing) | Roof | Stack gifts in the sack | Sack ripped |

**Toy types** unlock over time and need different stations:
- Wooden horse: carve → paint → wrap.
- Wind-up robot: carve → gears → paint → wrap.
- RC car: gears → circuit → battery → paint → wrap.
- Snow globe: snow-globe filler → wrap.
- Steam train: carve → steam press → gears → paint → wrap.

**Orders board:** Santa posts orders ("3 wind-up robots, blue"). Finishing an order pays coins and XP.
Bigger orders unlock at higher levels.

**Automation (later):** buy "helper elves" that run a station slowly on their own (idle income).
Upgrade stations for speed and quality, the classic simulator progression.

**Breakdowns:** every so often a station breaks. A broken station stops the line and shows smoke,
sparks and a red warning light. The player fixes it with the right tool (section 6). The first
breakdown of each station is a **required story task**; later ones are short repeats.

---

## 5. Progressive tasks

Tasks unlock in order on the **task board**. Each has: a goal, a mechanic, a reward
(coins + XP + item), and a clue and/or a UFO part. Optional side tasks give coins only.

### Chapter 1: New hire
1. **Welcome aboard.** Tutorial: make your first wooden horse. *(First 10 seconds: an elf waves you
   to the carving bench with a glowing arrow.)* Reward: hat, 50 coins. Clue 1.
2. **Clean the basement** (cleaning simulator).
   - Get the broom from the closet. The basement floor is covered in dust.
   - **Dust is real:** the floor uses a grid of dust patches (or a dust decal texture with a mask).
     Sweeping over a patch fades it out with a puff particle and a swish sound. A % counter
     shows progress; at 100% the task is done.
   - Spider webs: tap to clear. Old boxes: carry them to the shelf.
   - Upgrades later: wide broom, vacuum (steampunk, with a steam tank), auto-sweeper robot.
   - Reward: broom, 120 coins. Clue 2 (the glowing footprint under the dust).
3. **Fix the paint machine.**
   - Refill 3 colour tanks: carry paint buckets from storage and pour them in.
   - Fix the steam valve: turn it until the pressure gauge is in the green.
   - Recalibrate the scanner: hold up colour cards in order. When it scans *you*: "COLOUR: UNKNOWN".
   - Reward: wrench, paint upgrade, 200 coins. Clue 3.

### Chapter 2: Things keep breaking
4. **Fix the conveyor belt.**
   - Find 3 loose belt sections and drag them back in place.
   - Oil 4 rollers with the oil can.
   - Clear the jam: a strange humming metal part is stuck in the gears. Pull it out (hold).
   - Reward: oil can, 300 coins. Clue 4, **UFO part: Gyro Core**.
5. **Fix the elevator.**
   - Climb the shaft ladder, replace the snapped cable (drag the cable to 3 hooks).
   - Fix the control panel: rewire 4 wires by colour.
   - Test ride: the weight sensor reads "0 kg".
   - Reward: unlocks the upper floor and roof, 400 coins. Clue 5, **UFO part: Hull Plate** (in the
     shaft pit).
6. **Fix the snow-globe filler.** Replace the cracked glass, refill. One globe shows a tiny UFO.
   Reward: snow globes unlocked, 450 coins. Clue 7.

### Chapter 3: A trip to town
7. **Santa's errand.** Santa needs something from town (e.g. "a new pair of reading glasses and
   peppermint tea").
   - **Disguise:** elves can't be seen in town, so build a disguise in the wardrobe. Pick
     3 pieces (coat, scarf, sunglasses, fake beard, earmuffs). Each piece adds to a **disguise
     meter**. If it's too low, kids point and laugh and you have to leave.
   - Sneak through town: avoid the "nosy" NPCs' look cones (simple stealth). Buy the items at the
     shops with coins.
   - Mid-errand, your hat slips: a kid says "that elf has antennas!"
   - Reward: disguise wardrobe, 600 coins. Clue 6, **UFO part: Antenna Dish** (found in the toy
     store's "weird stuff" bin).
8. **Fix Santa's radio** (upper floor). Rotate the tuning dials until the signal bars are full.
   You hear the beeps: "Come home." Reward: 650 coins. Clue 8.

### Chapter 4: The truth
9. **Fix the boiler** (basement). Bleed 3 steam valves in order, refill the water, light the
   pilot. Unlocks basement level 2. Reward: **UFO part: Power Cell** (powering the boiler).
10. **Open the crate** (basement level 2). Find the key parts in 3 earlier rooms (small hunt).
    Inside: **UFO part: Engine**. Clue 9.
11. **The break-room mirror.** Take the hat off: your reflection is green. Clue 10, the reveal.
12. **Fix the sleigh launch rails** (roof). Align 4 rail sections and grease them. Reward:
    **UFO part: Navigation Crystal**.

### Finale
13. **Rebuild the UFO** in the yard: drag each of the 6 parts onto the frame, power it up with the
    crank, a short countdown, and launch. Santa waves goodbye. Ending screen + credits + a
    "Come back next Christmas" badge.
    - After the ending, the game continues: the player can keep making toys (endless mode),
      redecorate, and replay with a "visitor" hat cosmetic.

---

## 6. Tools and inventory

| Tool | Used for | From |
|---|---|---|
| Broom → wide broom → steam vacuum → auto-sweeper | Cleaning | Task 2, then shop |
| Wrench | Valves, bolts | Task 3 |
| Oil can | Rollers, rails, gears | Task 4 |
| Screwdriver | Panels, fuse boxes | Shop |
| Wire cutters | Circuit and elevator wiring | Shop |
| Flashlight | Dark basement level 2 | Shop |
| Disguise pieces | Town | Wardrobe (task 7) |

A hotbar shows tools (phone: big buttons on the right). Using the wrong tool on a broken machine
gives a "boing" sound and a "wrong tool!" pop-up, not a failure.

---

## 7. Progression and economy

- **Coins:** from orders, tasks and helper elves. Spent on station upgrades, tools, helper elves,
  cosmetics (hats, sweaters, broom skins).
- **XP / level:** unlocks new toy types, orders and story tasks. Required tasks need a level, so
  players grind the line a bit between story beats.
- **Station upgrades:** 5 levels each: faster, higher quality (more coins per toy), fewer breakdowns.
- **Cosmetics:** hats (the hat hides the antennas, a nice running joke), sweaters, tool skins.
- **Random items:** if you add mystery gift boxes, **show the odds** in the UI (Roblox rule, and
  required for anything paid).

All numbers (prices, speeds, breakdown chance, dust amount, disguise thresholds, XP per level) live
in **one ModuleScript: `ReplicatedStorage.GameSettings`**.

---

## 8. Systems to build (suggested order)

Build and test each one before the next (GAME_DEV.md rule 6):

1. **GameSettings** module + **data saving** (DataStoreService: coins, XP, level, tools,
   upgrades, completed tasks, clues, UFO parts). Test leave → rejoin.
2. **Task system:** task board UI, task states (locked / active / done), required vs optional,
   rewards. One ModuleScript `TaskService` with a table of task definitions.
3. **Clue Journal UI + UFO frame** in the yard that shows collected parts.
4. **Station framework:** one base script all stations share (input, minigame, output toy,
   feedback, break/repair state), then each station is a small config + minigame.
5. New stations in order: steam press → gear assembler → circuit table → battery charger →
   quality scanner → snow-globe filler → gift tube.
6. **Breakdown + repair system** (smoke/sparks/warning light, required tool, repair minigame).
7. **Cleaning system** (dust grid that fades, % counter, broom upgrades).
8. Story tasks 1-13 in order.
9. **Town + disguise + stealth.**
10. Helper elves (automation), station upgrades, cosmetics shop.
11. Ending sequence.

---

## 9. Feel checklist (every feature)

- [ ] Sound, shake and pop-up on every action (GAME_DEV.md rule 14)
- [ ] Works on phone: big touch buttons, scaled UI, checked in phone view
- [ ] Steampunk details: steam puffs, ticking gauges, spinning gears, brass sounds
- [ ] One UI kit for every menu (wood + brass frames, red/green buttons)
- [ ] Clues are hints only; the word "alien" appears only at the reveal
- [ ] Saves and loads correctly
