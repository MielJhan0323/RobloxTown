# Knit-Block Style Guide for Roblox "In This Town" Stories

Instructions for Claude. Follow this file whenever you are asked to make a character, scene, thumbnail or video frame "in the knit-block style", or an "in this town" story.
(Supplied by the user. CLAUDE.md's user rules - voice, length, reused sets, music - still apply on top of Part 2.)

- **Part 1 (sections 1-13):** how it looks
- **Part 2 (sections 14-22):** how the story is written, filmed and edited

---

# Part 1: The look

## 1. The style in one sentence

Blocky toy-like avatars with **smooth plastic faces**, **chunky sculpted hair** and **clothes made of real knitted yarn**, lit like an animated movie: warm light on one side, cool light on the other, glowing highlights, dark blue-purple background.

The look comes from **contrast**: simple shapes with rich materials and dramatic light. If the shapes get realistic, or the materials get flat, the style is lost.

## 2. Pick a mode first

| | Mode A: Cinematic (default) | Mode B: Studio |
|---|---|---|
| Use for | Story scenes, close-ups, thumbnails, video | Character sheets, line-ups, testing a design |
| Body | Softer: rounded shoulders, bent arms, natural pose | Strict blocks: straight arms and legs, facing front |
| Knit | Fine, slightly irregular yarn | Large, clean, regular V stitches |
| Eyes | Half-lidded, relaxed, thin brows | Wide open, bigger, more iris showing |
| Light | Dark scene, warm/cool split, neon accents | Bright soft key light, clean shadows |
| Background | Blurred night or fantasy set | Plain navy or cream wall, white floor |

Do not mix the modes in one image. If the user does not choose, use Mode A. In a story, daytime scenes keep Mode A's bodies, knit and faces but use the daylight in section 18.

## 3. Character shape

Use the **width of the head = 1 unit**. Values are starting points; adjust by eye.

| Part | Width | Height | Depth | Notes |
|---|---|---|---|---|
| Head | 1.0 | 0.95 | 0.95 | Rounded box, corner radius 0.2. Never a sphere. |
| Torso | 1.35 | 1.4 | 0.7 | Corner radius 0.06 |
| Each arm | 0.65 | 1.4 | 0.65 | Sleeve covers about 80%, hand is the rest |
| Each leg | 0.65 | 1.4 | 0.68 | Thin visible gap between the legs |
| Scarf or collar | 1.1 | 0.3 | 1.0 | Thick ring that hides the neck |

- Total height is about 4 heads including hair.
- Hands are simple blocks or mittens. **No fingers.**
- Every edge is bevelled. No razor-sharp edges, because bevels catch the light.
- Ears are optional: small, flat, half-buried in the head.
- **No nose.** The face stays empty between eyes and mouth.
- Mode A: taper the arms, round the shoulders, bend the elbows.

## 4. Face

The face is **flat artwork on a smooth 3D head**, like a decal. Do not sculpt it.

- **Eyes:** on or just above the middle of the face, about 0.4 units apart. White oval, periwinkle iris, dark pupil, small white highlight.
- **Upper lash line:** one thick dark curve. No lower lashes.
- **Brows:** short, thick, dark strokes in the hair colour. Mode A only; in Mode B they may be hidden by the hair.
- **Mouth:** one thin dark line, slightly curved, often higher on one side for a smirk. No lips or teeth.
- **Simple variant for side characters:** two black dot eyes with a tiny highlight and a thick curved smile.
- **Expression:** calm and confident. Small changes to lids and mouth do the acting.

**Signature eye sparkle ("aura" moment):** a white four-point star over each eye, long thin arms, slightly rotated, bright enough to bloom. Use it only for a dramatic beat, not in every shot.

## 5. Hair

- One **solid sculpted mass**, like carved clay or moulded plastic. Never individual strands.
- Surface has deep flowing **grooves** that follow the direction of the hairstyle.
- Big, exaggerated silhouette that overhangs the forehead and is wider than the head.
- Glossier than the clothes, with long highlights along the ridges.
- A few chunky pointed tufts at the side or back.

## 6. Materials

This is the most important section. Each material must look clearly different from the others.

| Material | Roughness | Bump | What you should see |
|---|---|---|---|
| Skin | 0.45 | none | Smooth matte vinyl, soft gradient, no pores |
| Hair | 0.30 | strong grooves | Satin gloss, long highlights |
| Knit (sweater, scarf) | 0.90 | strong | Raised V-shaped yarn, dark gaps, fuzzy lit edges |
| Trousers, leather | 0.60 | light grain | Quieter than the knit |
| Buckle, small metal | 0.30 | none | Small bright accent |

**Knit rules**

- Stitches are stacked **V shapes in vertical columns**. Each V is two fat leaning strands.
- Mode B: about 8 to 10 columns across the torso. Mode A: about 20 to 30, slightly uneven.
- The yarn must have **real depth** (bump, normal or displacement map). A flat printed pattern is wrong.
- Gaps between stitches are a darker version of the same colour, never black.
- The scarf's stitches follow its curve. Add a yarn ball on the end or collar.
- Add thin pale fuzz where light hits the edge (sheen, or a rim light).

**Knit height map (JavaScript).** Tile it, use it as a bump map, and multiply it into the base colour for the dark gaps.

```js
// u, v in 0..1 for one stitch. Returns height: 0 = gap, 1 = top of yarn.
function knitHeight(u, v) {
  const x = Math.abs(u - 0.5) * 2;              // 0 at V centre, 1 at edge
  const f = (((v + 0.6 * x) % 1) + 1) % 1;      // slanted strand
  const across = Math.sqrt(Math.max(0, 1 - (2 * f - 1) ** 2));
  const along = Math.pow(Math.max(0, 1 - (2 * x - 1) ** 2), 0.35);
  return across * along;
}
// colour = baseColour * (0.45 + 0.55 * knitHeight(u, v))
```

## 7. Colour

Base colours before lighting. They are estimated from the reference frames, where light has already shifted them.

| Use | Hex |
|---|---|
| Sweater green | `#7FA35A` |
| Scarf red | `#C93A2B` |
| Hair, dark auburn | `#5E241B` |
| Light skin | `#F3D9BC` |
| Tan skin | `#E3B07F` |
| Brown skin | `#9A5236` |
| Trousers and belt brown | `#624323` |
| Buckle gold | `#E4BB49` |
| Purple hoodie | `#5A1FB0` |
| Iris periwinkle | `#7C86E0` |
| Studio navy wall | `#203975` |
| Studio cream wall | `#D3C7A5` |
| Cinematic blue | `#2A45C0` |
| Cinematic near-black | `#0D0D12` |
| Neon violet accent | `#8A2BFF` |

- Give each character **two main clothing colours plus one small accent**.
- Clothes are saturated; skin is softer. The character should stand out from a cool background.
- New characters get their own palette and hairstyle. Do not reuse green sweater, red scarf and auburn hair for everyone.

## 8. Lighting

**Mode A: Cinematic**

1. **Warm key** from one side, orange `#FF9A5C`. It colours that half of the face.
2. **Cool fill** from the other side, lavender `#B9B4FF`, about 40% of the key's strength.
3. **Rim light** from behind, pale blue or white. Outlines hair and shoulders.
4. **Neon accents** in the background: thin blurred violet and blue streaks, a few red.
5. **Bloom** on the brightest spots only: eye sparkles, white fabric, rims.

The warm-to-cool change must be visible **across the face itself**.

**Mode B: Studio**

1. Large soft warm-white key, front and slightly to one side.
2. Weak cool fill.
3. White rim light so edges glow slightly.
4. Soft contact shadow under the feet.

Both modes: soft shadows, ambient occlusion where parts meet, filmic (ACES) tone mapping. Highlights on skin must keep some colour and not burn to pure white.

## 9. Camera and background

- **Close-up:** head fills 60 to 80% of the frame, slight tilt, shallow depth of field.
- **Two-shot:** knees up, characters slightly angled toward each other, eye level.
- **Line-up (Mode B):** full body, straight on, camera at chest height.
- Use a longer lens (about 50 to 85 mm) so the blocks do not distort.
- Backgrounds are simpler and blurrier than the character. Mode A sets can use cobblestone floors and deep blue skies.

## 10. Captions (video frames only)

- Bold old-style **serif**, such as Palatino Bold or Book Antiqua Bold.
- White-to-silver vertical gradient, thin dark navy outline, soft drop shadow.
- One to three words at a time, sentence case, in the lower-middle of the frame.
- Never cover the face.

## 11. How to build it

**If you are writing 3D code (Three.js or Blender)** work in this order, and render to check after each step:

1. Rounded-box body in flat grey. Check the proportions.
2. Hair as one grooved mass. Check the silhouette.
3. Face as a flat texture or thin shapes on the front of the head.
4. Materials, starting with the knit.
5. Lights, then bloom and depth of field last.

Three.js: `RoundedBoxGeometry`, `MeshPhysicalMaterial` (use `sheen` on the knit), `ACESFilmicToneMapping`, `UnrealBloomPass`. Blender: bevel modifier, Principled BSDF, bump or displacement for the knit.

**If you are writing a prompt for an image generator**, fill in the brackets:

> 3D render of a blocky toy-like avatar with a smooth rounded-cube head and no nose, [HAIR COLOUR AND SHAPE] hair sculpted as one solid glossy mass with deep grooves, simple flat decal face with [EYE COLOUR] eyes and a thin confident smirk, wearing a [COLOUR] chunky knitted [GARMENT] with visible raised V-stitch yarn texture and a [COLOUR] [ACCESSORY]. [POSE OR ACTION]. Warm orange key light on one side of the face, cool lavender fill on the other, bright rim light, soft bloom, shallow depth of field, [BACKGROUND] with blurred violet and blue neon streaks. Cinematic animated film lighting, high detail fabric.

Avoid list:

> realistic human proportions, nose, fingers, individual hair strands, skin pores, flat printed knit pattern, flat lighting, 2D cartoon, pixel art, sharp unbevelled edges, extra limbs, logos, watermark

If the generator accepts reference images, attach one and say: "match the materials and lighting, but use a new character."

**If you are drawing in SVG or CSS**, tell the user it can only approximate this style. Offer 3D code or an image prompt instead.

## 12. Common mistakes

| Looks wrong | Fix |
|---|---|
| Cheap or plastic all over | Raise knit roughness and bump; make skin and hair differ |
| Knit looks like wallpaper | Add depth, darken the gaps, light it from the side |
| Knit looks like scales or leaves | Make stitches smaller and rounder, soften the gaps |
| Hair looks like stacked slices | Curve the grooves so they flow, vary their spacing |
| Face is blown out | Lower the key light or exposure |
| Flat, like a game screenshot | Add the warm/cool split, rim light and background blur |
| Character looks stiff | Tilt the head, bend the arms, shift the weight |

## 13. Final check

Look at the actual render before you deliver it. Fix every "no".

- [ ] Is the head a rounded block with no nose?
- [ ] Is the hair one sculpted mass with flowing grooves?
- [ ] Can you see individual raised stitches?
- [ ] Do skin, hair and knit look like three different materials?
- [ ] Mode A: is one side of the face warm and the other cool?
- [ ] Is there a rim light separating the character from the background?
- [ ] Is the background simpler than the character?
- [ ] Is this an original character, not a copy of an existing one?

---

# Part 2: "In this town" stories

Use this part whenever the user asks for a story, episode, script or video. Part 1 controls how it looks. Part 2 controls how it is told.

## 14. The format

A short vertical story in a blocky town. The narrator opens with **one strange rule** everyone lives by. One character breaks it, gets caught by it, or finds out what it really means. The last line is a twist.

| Setting | Default |
|---|---|
| Frame | 1080 x 1920 (9:16), 30 fps |
| Length | 45 to 75 seconds |
| Script | About 200 words per minute: 150 words for 45 s, 250 for 75 s |
| Shots | A new shot every 1 to 2 seconds |
| Cast | 1 hero, 1 or 2 side characters, 3 to 6 background townspeople |
| Places | 2 to 4 sets, reused from different angles |

If the user gives only a rule, do not ask questions. Write the story with these defaults.

## 15. The rule

A good rule passes all four tests:

1. **One sentence.** "In this town, [everyone / nobody / every time]..."
2. **You can see it.** It changes something on screen (size, colour, objects, behaviour).
3. **It hurts someone.** The hero has a clear reason to hate it or break it.
4. **It has a loophole** or hidden reason that can become the twist.

Weak: "In this town, people are sad." Strong: "In this town, every lie makes your house one floor taller."

Invent new rules. Do not reuse a rule, script or catchphrase from another creator's video.

## 16. Story shape (60 seconds)

| Time | Beat | What happens |
|---|---|---|
| 0-3 s | Hook | Say the rule while the picture proves it. No intro, no greeting. |
| 3-10 s | Normal life | Three quick, funny examples of people living with it |
| 10-18 s | Hero | Why the hero is different, and what they want |
| 18-32 s | Break | The hero breaks or cheats the rule, and it works |
| 32-46 s | Cost | It gets worse in three fast steps |
| 46-55 s | Turn | The truth about the rule comes out |
| 55-60 s | Last line | One short, flat sentence that changes the meaning of the hook |

Decide the last line **before** writing the rest.

**Narration rules**

- Short, plain sentences, mostly under 12 words. One idea and one picture per sentence.
- Deadpan voice. The narrator never explains the joke.
- Link events with "but" and "so", not "and then".
- Pick first person ("everyone except me") or third person and keep it.
- Keep it suitable for young viewers: no gore, sexual content or real people.

**Example (tone and rhythm only, do not reuse):**

> In this town, every lie makes your house one floor taller. The baker has two floors. The mayor has forty. My house has never grown. So everyone trusts me. One day the mayor asked me, "Is my tower safe?" I looked at the cracks. I said yes. That night, my house grew one floor. By morning, his was gone. Now I'm the mayor. And I love my new view.

## 17. Shot list

Write this table **before** building anything:

| # | Time | Narration | Shot and camera move | Character action | Sound |
|---|---|---|---|---|---|
| 1 | 0.0-1.8 | In this town, every lie... | Low wide, fast push-in | House shoots up a floor | Whoosh, thud |

- Shot 1 must be the most surprising picture in the video.
- Alternate sizes: wide, close-up, medium. Never put two similar shots in a row.
- Every shot moves: push-in, orbit, swoop, whip pan or small handheld drift.
- Keep the face or main action in the middle of the frame, above the captions.
- Save the **eye sparkle** for one moment, usually when the hero gets away with it.

## 18. The town

- Build it from the same rounded blocks: small houses, one main street, a square, street lamps, simple trees.
- **Knit is for clothing.** Buildings are painted plastic, wood and stone, so characters stand out.
- Set the light by the story beat:

| Beat | Light |
|---|---|
| Hook, normal life | Bright warm day, blue sky, saturated colours |
| Break, cost | Sunset to dusk, stronger warm/cool split |
| Turn, last line | Full Mode A night: deep blue, neon accents, rim light |

- Show the rule in the background too. If lies grow houses, the skyline is uneven in every shot.

## 19. Characters and movement

- Write a **character sheet** first (Mode B): hair, skin, two clothing colours, one accent, one prop. Reuse it word for word in every shot, so the character never changes.
- Classic six-part rig: head, torso, two arms, two legs. Add an elbow bend only for Mode A close-ups.
- Movement is snappy: strong pose, quick move, small overshoot, hold.
- Walk: arms and legs swing opposite each other, with a slight body bob.
- Lips do not need to sync. Swap between 4 or 5 face decals: neutral, smirk, shocked, sad, angry.
- Background people always do something: walk, turn, react.

## 20. Voice, sound and captions

- **Voice:** fast, clear, flat delivery. Use an AI voice, the user's own, or one they have permission to use.
- **Music:** one simple loop, quiet under the voice. Cut it for half a second before the twist. Use music the user is allowed to post.
- **Effects:** one for each visible action (pop, whoosh, thud, ding).
- **Captions:** the style in section 10, 1 to 3 words at a time, timed to the voice. Keep them out of the bottom 20% of the frame, where app buttons and text sit.

## 21. Working order

1. Rule and last line
2. Script, with word count checked against the length
3. Character sheets
4. Shot list
5. Voice recording, because its timing sets every cut
6. Build the characters and town once, then reuse them
7. Render **one still per shot** and check them all before animating
8. Animate, render, then add captions, effects and music

If a full render is slow, keep the lighting and knit, and lower the samples, blur and background detail first.

## 22. Episode check

- [ ] Is the rule spoken and visible in the first 3 seconds?
- [ ] Does the picture change every 1 to 2 seconds?
- [ ] Would the story make sense with the sound off?
- [ ] Does the hero look identical in every shot?
- [ ] Does the last line change the meaning of the first?
- [ ] Are the captions readable and clear of faces and app buttons?
- [ ] Are the story, characters and music original or allowed?
