# Roblox game dev rules (for laptop Claude)

Read this before any work on a Roblox game. These rules keep the game from feeling "made by AI":
the big cause is guessing, so most rules here replace guessing with asking, measuring and testing.
Works with Roblox Studio's built-in MCP server (see `RECORDING.md` for the one-time connection).

## 1. Before building: remove the guessing

1. **Ask first.** Before building anything new, ask the user up to 5 short questions about what
   they want (look, size, feel, who it's for). Don't start until they've answered.
2. **Get exact words.** If a request is vague ("make a sword"), ask for or propose a specific
   version ("a curved katana with a glowing blue edge") and confirm it.
3. **Place and size everything.** Every new object needs a location, a facing and a size relative
   to something known (spawn, the player, an existing part). If the user didn't say, propose one
   and confirm: "a shop next to spawn, facing the player, about 2x a player's height".
4. **Ask for a picture.** If the user says "make it look cool" or similar, ask them to paste a
   screenshot or reference image instead. A picture beats any adjective.
5. **Know the core loop.** Before the first build, write the loop in 1-2 sentences:
   "The player does X to get Y, so they can unlock Z." If you can't, ask until you can.
   Put it at the top of `GAME.md` (section 4).

## 2. While building

6. **One feature at a time.** Build one feature, test it, show it, then the next. Never do ten
   half-finished things at once. If the user asks for several, list them and do them in order.
7. **Test your own work.** Never say "done" without checking. Press Play in Studio
   (`start_stop_play`), check the output/console for errors, and confirm the feature actually
   works. Then do a second and third pass looking for what's wrong or ugly ("fidelity passes")
   and fix it before reporting.
8. **Real errors only.** When something breaks, read the actual red error from the Studio output
   window (`get_console_output`) instead of guessing. If the user just says "it's broken", ask
   what they did and what happened, or ask for a screen recording.
9. **Save before big changes.** Before any big or risky change, tell the user to save / publish so
   Studio's **version history** has a copy to roll back to (File > Version History). Never
   delete or rebuild large parts of the place without that.
10. **Match effort to the task.** Plan whole systems carefully; do tiny fixes (a colour, a number)
    quickly without over-thinking.

## 3. Style and feel

11. **Lock the art style first.** Before making any models, agree on a style reference sheet
    (colours, materials, shapes, proportions) and save it in `GAME.md`. Every new asset must
    match it, so nothing looks like it's from a different game.
12. **UI as a kit.** Design all UI as one kit up front: one font, one button style, one panel
    style, one colour palette, one corner radius. Build every menu from that kit.
13. **Sound is half the feel.** Every important action gets a sound. Use good, consistent sounds
    from the Creator Store (`search_asset` / `insert_asset`); replace janky ones.
14. **Feedback on every action.** Each player action gets three kinds of feedback: a **sound**,
    a **shake/bump** (camera or object), and a **pop-up** (number, text or particle). If a click
    gives no feedback, it feels broken.
15. **Phone first.** About 80% of Roblox players are on phones. Every menu must scale (use
    scale-based sizes, `UIAspectRatioConstraint`, big touch targets). Check it in Studio's device
    emulator (phone view) before calling UI done.

## 4. Game design rules

16. **First 10 seconds.** A new player must have something obvious to do within 10 seconds of
    spawning: a guided first match, an arrow, a glowing first goal. No standing around confused.
17. **One settings script.** Put every tunable number (speeds, prices, damage, bot difficulty,
    spawn rates, cooldowns) in one ModuleScript, e.g. `ReplicatedStorage.GameSettings`, so the
    user can change them without asking.
18. **Saving is top priority.** Use DataStores so players keep coins, unlocks and settings after
    leaving and rejoining. Test it: leave, rejoin, check everything came back, including after
    changing settings. Losing progress is the fastest way to lose players.
19. **Show the odds.** Anything random (crates, eggs, spins), especially anything paid, must show
    its odds in the UI. Roblox requires this for paid random items; skipping it can get the game
    taken down.
20. **Kid-safe and original.** Original names, characters, art and maps. Never copy another
    game's look or levels.

## 5. Memory and routine

21. **Keep `GAME.md`.** In the game's folder, keep a `GAME.md` with: the core loop, the art style
    sheet, the UI kit, the settings-script path, what's done, what's next, and known bugs.
    Read it at the start of every session; add new decisions to it as you go.
22. **Turn repeats into skills.** If the same multi-step job comes up twice (e.g. "make a new
    weapon in our style", "make thumbnail concepts"), write its steps down as a skill or a section
    in `GAME.md` so it's one sentence next time.
23. **Permissions before long runs.** Before the user leaves Claude working for a long time,
    remind them to set permissions (auto mode / allow rules) so you don't stall waiting for a "yes".

## 6. Shipping

24. **Watch a real player.** Remind the user to watch someone play without helping. Everything
    they have to explain is a thing to fix.
25. **Package it like a video.** Icon and thumbnails decide clicks. Make 3+ versions, based on
    the *structure* of top games' thumbnails (layout, focal point, contrast), never their content.
    Add an in-game photo-mode camera (hides UI and the player) for clean screenshots.
26. **Ads: small and steady.** Spend small amounts over a longer time, not a lot in a few days,
    so Roblox's ad system can learn who likes the game.

## Checklist before saying "done"

- [ ] Pressed Play and it works, with no red errors in the output
- [ ] Did at least 2 polish passes and fixed what they found
- [ ] Every action has sound + shake + pop-up feedback
- [ ] UI checked in phone view
- [ ] Numbers are in the settings script
- [ ] Progress saves and loads (if this feature touches saved data)
- [ ] `GAME.md` updated
