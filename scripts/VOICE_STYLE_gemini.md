# Voice style from the "In this town, IT'S CHRISTMAS!!!" reference, for Google AI Studio (Gemini TTS)

## What the audio does (measured)

| | Measured | What it means |
|---|---|---|
| Length | 1:54, 36 spoken lines | Mostly dialogue, a few narrator asides |
| Pace | ~3.5 words/s while talking; median gap between lines **0.34 s** | Lines are short and land almost on top of each other: snappy cartoon back-and-forth, no dead air |
| Line length | 1-8 words, most under 1.5 s | One idea per line; many one-word lines ("What?", "We?", "Dad?", "Huh?") |
| Kid voices | pitch around 400-550 Hz, very bright (spectral centroid ~3.3-3.5 kHz) | High, pitched-up "cartoon kid" sound, much higher than a normal teen |
| Narrator asides | lower (~150-300 Hz), flatter, centroid ~2.2 kHz | "So anyway...", "Unfortunately, that was the easy part." - dry, deadpan, aside to the viewer |
| Deep characters | ~70-80 Hz (Santa "Ho, ho, ho!", corrupted dad "How adorable.") | Huge contrast: very low, slow, heavy |
| Mix | voice ~ -17 dB RMS, music/SFX beds -15 to -19 dB; -13.4 LUFS, loudness range only 4.6 LU | Loud, dense, heavily compressed; voice must be punchy and close-mic to survive the music |

**Character of the delivery**
- **Energy:** high and bouncy for the kids, with sudden jumps: calm → yelling ("AHHH!") → deadpan in one breath.
- **Tone:** comedic, sincere-but-silly. Big emotions played straight (pleading, panic), then undercut by a dry aside.
- **Timing:** quick cue pickups, interruptions mid-word ("Celebrating Christmas aga-", "I don't want to get involved-"), repeated words fired fast ("Please, please, please, please, please!").
- **Rule line:** the opening "In this town, IT'S CHRISTMAS!" is shouted on the last words, almost a cheer.
- **Mic:** close, dry, no room echo, crisp consonants, a little breathy on whispers.
- **Narrator persona:** a kid talking straight to the viewer, casual, slightly sarcastic, like telling a friend a crazy story.

## 1. Style instructions (paste into the "Style instructions" / system box)

```
Voice-acting style: a fast, punchy Roblox animated short for YouTube Shorts. Speak like a cartoon character, not a narrator reading a script.

Delivery:
- High, bright, youthful kid voices (think animated TV show), close to the mic, dry studio sound, no echo, crisp consonants.
- Very snappy timing: pick up every cue almost instantly, with only a tiny pause (about a third of a second) between lines. No dead air, no slow dramatic pauses unless the line says "(pause)".
- Big, exaggerated emotions played sincerely: real panic, real begging, real excitement. Then switch instantly to a flat, dry, deadpan aside when the narrator talks to the viewer.
- Short lines get one strong emphasis word. Shout the key word of punchlines. One-word reactions ("What?", "Huh?", "We?") are quick and sharp.
- Lines ending in a dash are cut off mid-word, as if interrupted.
- Repeated words ("please, please, please") are fired fast and rising.
- Deep characters are extremely low, slow and heavy, with weight on every word, for contrast with the kids.
- Overall energy: playful, comedic, loud, like it has to cut through loud background music.
```

## 2. Speaker setup for Aura Drop (multi-speaker mode)

| Speaker name | Gemini voice | Why |
|---|---|---|
| Ace | **Puck** (upbeat) - or **Fenrir** (excitable) | cocky teen boy, quick swings to panic |
| Ellie | **Leda** (youthful) - or **Zephyr** (bright) | confident girl, cold then sweet |
| AuraLord | **Algenib** (gravelly) - or **Charon** | very deep, bored, heavy |
| Kid | **Laomedeia** (upbeat) - or **Autonoe** (bright) | small kid, flat and innocent |

Tip: the reference kids sound pitched up. Generate at normal pitch, then I raise Ace/Ellie/Kid in the edit (our voice_fx, +5.5 semitones), so it sounds like the reference without robotic artefacts. Do NOT pitch the Aura Lord.

## 3. Scene prompts (paste into the "Scene" / director's notes box, one per take)

**A. Opening rule + examples (shots 1-10)**
```
Scene: a sunny, busy Roblox town square. Ace, a cocky teenage boy who is the most famous person in town, talks straight to the viewer like he's showing off to a friend. Upbeat and smug. The rule line is confident; the three examples are quick and playful, almost a list read with a grin; "That's me. One million aura." is slow, cool and full of himself.
```

**B. The trip and the begging (shots 11-22)**
```
Scene: in the middle of the crowded square Ace trips on nothing and face-plants. His narration goes flat and deadpan for "I tripped. On nothing." Then real panic: "No, no, no, no! My aura!" is fast, rising, voice cracking. Each begging line gets more desperate and higher. The little kid with the phone answers in a flat, innocent, slightly smug voice, completely unbothered.
```

**C. Ellie's entrance (shots 23-28)**
```
Scene: a dark, quiet alley next to the square. Ellie, a confident girl, leans on the wall with her arms crossed. "Ha." is one short, dry, unimpressed laugh. "You're so pathetic." is low, slow, cold and close to the mic, almost a whisper, very menacing for a kid. Then Ace narrates in an awed, dramatic voice: "Her name was Ellie. And she just mogged me in front of the whole town."
```

**D. The deal (shots 29-37)**
```
Scene: same alley, light comedy. Ace begs like a puppy. Ellie switches from sweet to dead serious in a heartbeat: "I'll help you" is sugary; "On one condition" is sly; "You marry me" is flat and completely serious. Ace's "What?" is a sharp, shocked squeak. "Take it, or stay at zero" is casual and smug. Ace's "I've never said yes so fast" is a dry, deadpan aside to the viewer.
```

**E. The Aura Lord fight (shots 38-52)**
```
Scene: a windy rooftop at sunset facing a giant on a tower. Ellie is intense and commanding ("Aura isn't given. It's taken."), shouting "Pose. Now." and "Together!" like battle cries. The Aura Lord is enormous: extremely deep, slow, bored, as if these kids are not worth his time: "You two? ... Pathetic." Ace narrates the fight fast and hyped, then "Ten million." is quiet and amazed.
```

**F. Ending (shots 53-56)**
```
Scene: back in the sunny square, crowd cheering. Ace is calm and cocky again: "I'm back." Ellie, cheerful and sweet, drops the bomb: "Great. Now you have to meet my dad." Ace answers with a tiny, horrified whisper: "...Your what?" End immediately after, no trailing breath.
```

## 4. Text to paste (multi-speaker script)

Use the speaker names exactly as set up above. Keep each line on its own row.

```
Ace: In this town, your aura decides how strong you are.
Ace: Hold a door? Plus fifty.
Ace: Wave back at someone who wasn't waving at you? Minus two hundred.
Ace: Drop your ice cream in public? Minus five hundred.
Ace: And the guy at the top? That's me. One million aura.
Ace: Then, in the middle of the town square... I tripped. On nothing.
Ace: One million...
Ace: No, no, no, no! My aura!
Ace: Nobody saw that.
Kid: I saw that.
Ace: Please. Forget it. I'll pay you.
Kid: I'm posting it.
Ace: Please! I'm begging you!
Ellie: Ha.
Ellie: You're so pathetic.
Ace: Her name was Ellie. And she just mogged me in front of the whole town.
Ace: Teach me. I need my aura back.
Ellie: I'll help you. On one condition.
Ace: Anything.
Ellie: You marry me.
Ace: What?
Ellie: Take it, or stay at zero.
Ace: I've never said yes so fast.
Ellie: Aura isn't given. It's taken. We beat the Aura Lord.
AuraLord: You two? Pathetic.
Ellie: Pose. Now.
Ace: So we posed. He posed harder.
Ace: Every pose, the numbers climbed.
Ellie: Together!
Ace: Ten million.
Ace: I'm back.
Ellie: Great. Now you have to meet my dad.
Ace: ...Your what?
```

Multi-speaker mode allows only 2 speakers per generation. So do it in passes:
1. **Ace + Ellie** (most lines): paste all their lines.
2. **Ace + Kid:** shots 17-22.
3. **AuraLord** alone (single speaker): "You two? ... Pathetic."
Download each as WAV/MP3 and send them; I cut and line them up.
