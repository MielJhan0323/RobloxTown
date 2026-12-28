# Reference breakdown: "In this town, IT'S CHRISTMAS!!!" (1:54, 1080x1920, 30 fps)

Analysed frame by frame (first 5 s every frame, the whole video at 2 fps, plus cut detection).
Copy the **craft**, never the story, characters, names or lines.

## Pace
- **89 cuts in 114 s**: median shot **1.07 s**, mean 1.28 s. Nothing holds longer than about 2.5 s.
- Every cut changes the shot size or the angle. Wide and close-up alternate, and two similar shots never sit next to each other.
- Big beats get a burst of 3-5 cuts under 0.5 s each (a scream, a hit, a reveal).

## First 5 seconds, shot by shot
| Time | Shot | Movement |
|---|---|---|
| 0.0-0.8 | Medium-wide, living room | Kid spins 180° from facing away to facing camera, arms flung out, lands in a pose |
| 0.8-1.3 | Same angle | Big jump, arms up in a V, legs apart; shout caption appears |
| 1.3-2.3 | Fast push-in to a head close-up | Head and torso sway side to side; the face decal swaps 3 times (big-eye grin → squint laugh → wobbly mouth) |
| 2.3-2.8 | Back to medium | Side-to-side sway, ornaments on the floor |
| 2.8-3.4 | Low angle up the stairs | Kid runs down at camera, arms flailing, ends face-filling-frame with gritted teeth |
| 3.4-4.5 | Fireplace | Soot burst, new character pops out with spiral dizzy eyes, then blinks open |
| 4.5-5.0 | Two-shot from the side, then extreme face close-up | Scream |

## Camera
- Lots of **extreme close-ups**: the head fills 70-90% of the frame, often cut off at the top.
- Fast **push-ins** on reveals; **low angles** and tracking in action; ¾ two-shots for dialogue.
- Inserts: a snow globe as a flashback frame, a clock showing the deadline, stockings with names.
- The camera is always moving a little except on gag holds.

## Acting
- **The face does the acting.** It changes every 0.3-1 s, on the words: big eyes, sparkle eyes, tears, spiral dizzy eyes, gritted teeth, squint laugh, angry brows, a blank deadpan.
- **The body is big and readable**: spins, jumps, flails, falls, arms out, hands on cheeks, pointing. Characters are never still; even in dialogue they sway or gesture.
- Props show story continuity: band-aids on the kid after he gets hurt.

## Characters
- R6 shape with **layered 3D clothing**: hoodie with drawstrings and pocket, puffy dress with fur trim, mittens, Santa hat, horns. Real mesh hair.
- Cartoon decal faces: big white eyes with thick outlines and highlights, simple open mouths. Faces stay readable at phone size.

## Sets and light
- **Interiors:** warm and saturated. Fairy-light garlands everywhere (coloured bulbs with bloom), a brick chimney, a clock, a tree, presents, stairs, rugs, framed pictures. Every corner is dressed.
- **Night exteriors:** deep blue sky, green aurora, low-poly snowy mountains, glowing windows, snow particles, rim light on characters.
- **Villain lair:** red/purple, neon cracks on the floor, chains, cages, blue stained glass.
- Light always separates the character from the background: rim light at night, warm key indoors.

## Effects
- Soot and smoke puffs, a portal tunnel, sword slash trails, ice shards, impact stars, light bursts, shatters, aurora, falling snow.

## Captions
- **Dialogue:** sentence case, white or yellow, black outline, **small**, on the chest. 2-5 words at a time, not one word.
- **Shouts:** BIG caps in yellow or blue at the top of frame ("AAAAAAAAH!"), sometimes stacked twice.

## Story shape (structure only)
Rule hook in 1 s → crash-in inciting event → identity reveal → flashback in an insert → villain and deadline →
plea and refusal → travel set-piece → training → mid boss → final fight → win → final gag.
Comedy and stakes alternate every few lines.

## What our renders must change (to-do)
1. Cut every ~1 s with alternating sizes; add extreme face close-ups and push-ins.
2. Face swaps every word; add sparkle, tear, spiral, gritted-teeth and deadpan faces.
3. Bigger body acting: spins, jumps, flails, sways; never a still pose.
4. Dress interiors fully (garlands, clock, tree, chimney, frames, rug, presents); bloom on bulbs.
5. Night scenes: deep blue, aurora, snow, rim light.
6. Captions: small sentence-case dialogue on the chest, big coloured caps for shouts.

## Measured map of the Christmas reference (tools/ref_motion.py, optical flow per shot)
Same tool on our ZERO v1 for comparison. Units: pixels per 0.1 s at 216x384 (pan/tilt/subject), 0-100 (bright/contrast/sat), R-B (warm).

| Metric | Reference | Our ZERO v1 | Rule for us |
|---|---|---|---|
| Median shot | 1.02 s | 1.40 s | cut every ~1 s; long shots only for big reveals |
| Subject motion (p90 residual flow) | **8.0** (p75 10.5) | 2.4 | characters move ~3-4x more: big fast poses every beat |
| Camera moving | **67 %** of shots (mostly tilt, then pan/push) | 20 % | most shots move in 3D: tilt-ups on reveals, push-ins, tracking |
| Saturation | **58** | 27 | double the colour: saturated clothes + coloured lights |
| Contrast | **23** | 18 | darker darks, brighter highlights |
| Warmth | split: home **+60..+110**, night **-30..-80** | ~+8 everywhere | each scene clearly warm OR clearly cold, never neutral |

Patterns by act:
- **Home / comedy (0-15 s):** very warm (fairy lights, lamps), camera mostly still, but characters move constantly
  (subject 5-12), cuts 0.3-1.5 s, face close-ups fill the frame.
- **Lore / flashback (15-27 s):** neutral-to-cold, slow push-ins and tilts over painted-looking wide shots.
- **Adventure night (43-68 s):** deep blue + green aurora + snow, camera almost always moving (tilt/pan/push),
  subject motion 8-14: running, sliding, flying, swinging.
- **Villain lair (61-77 s):** red/purple, chains, glowing cracks; low angles, push/pull on faces.
- **Ending (96-110 s):** back to warm.

Visual patterns (from the per-shot first/last frame map):
- Heads are huge in frame: ~60 % of shots are close / medium-close; the face often fills the screen.
- Every frame is dense: props at every edge (fairy lights, clock, tree, presents, frames), blurred foreground props.
- Strong coloured rim light on every character; glow/bloom on lights; snow/particles in the air.
- Acting: arms flung wide, hands on head/face, leaning into the lens, characters flying into frame; a new
  face on every beat; impacts get a camera shake.
- Low angles for heroes and villains; tilt-up reveals for big things (monster, snowman, mountain).
- Each spoken line gets its own shot, often 2-3; inserts for objects (map, picture, clock).
