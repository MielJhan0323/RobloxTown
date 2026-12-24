# Recording guide (for Claude on the laptop, with Roblox Studio MCP)

When the user says **"record <slug>"**:

1. Run `bash ~/RobloxTown/tools/laptop/sync.sh` to get the latest scripts.
2. Read `scripts/<slug>.md` (shot list: what each shot must show) and, if it exists,
   `scripts/<slug>.setup.md` - the sets to build once, the cast, and a per-shot plan with
   **faces, face changes, meter text and camera**. Follow the setup sheet; it's the easy path.
   First time in a place: create a ModuleScript `ReplicatedStorage.StoryKit` from
   `tools/laptop/StoryKit.lua`, and fill its `FACES` table with classic face decal ids from the
   Toolbox / Creator Store (search terms are in the comments). Keep those ids for every story.
3. Work through the shots **grouped by location** (build each set once, reuse it), in Roblox Studio:
   - real Roblox avatars + Toolbox models; warm sunset lighting for `warm`, darker/bluer for `sad`/`night`;
   - pose characters to match the pose/expression column; keep recurring props identical across shots;
   - **faces matter most** (like the reference videos): set the shot's face with `K.setFace`, and when
     the plan says `a -> b @t`, start the recording first, then run `K.faceSequence` so the face
     changes on camera;
   - vertical 9:16 camera. **Framing rule: the WHOLE head is always in frame with a little space above
     the hair**, eyes about 1/3 down from the top, chest in the middle (captions sit there). Never cut off
     the eyes or the top of the head. "close" = head + shoulders (not just a face filling the frame),
     "medium" = waist up, "wide" = whole body + the set. Props in inserts must be readable (meter text
     legible, the whole bracelet/pudding visible), not a blur of color;
   - before recording, make sure **nothing covers Studio** (no Terminal, browser or video player on top):
     the capture records whatever is on screen in that rectangle;
   - shots with movement: start the animation first.
4. Record each shot with macOS screen capture over **only the 3D view**, mouse moved out of view:
   `screencapture -x -v -V <sec+1> -R x,y,w,h ~/RobloxTown/raw/<slug>/shot_XX.mov`
   (`XX` = the shot number with two digits; record ~1 s longer than the Sec column).
5. Check each file exists and isn't empty before moving on. Don't take screenshots to check your work
   unless a recording failed (saves usage). Do 10 shots, then stop and tell the user, so they can `/clear`.
6. When all shots are done, tell the user: "Upload `~/RobloxTown/raw/<slug>/` to the shared Drive
   folder and send the link to the cloud Claude."

Tips: same lighting/sky across a story; avoid UI, grid, selection outlines in frame; if a shot
can't be built exactly, get as close as possible and note it for the user.

## Connect laptop Claude to the Roblox Studio workspace (one-time setup)

Roblox Studio has a built-in MCP server. Once it's connected, Claude Code on the laptop can see and
edit the open place directly: explore `workspace` (e.g. `workspace.Town.Sets`), run Luau, read and edit
scripts, insert Creator Store assets, and start or stop play mode. No more pasting into the command bar.

1. Update Roblox Studio to the latest version and open your place.
2. In Studio: **Assistant** > **Assistant Settings** > **MCP Servers** > **Quick connect**, and turn on
   **Claude Code**. (If Claude Code isn't listed, restart Studio once.)
3. If Quick connect doesn't work, add it by hand in Terminal, from `~/RobloxTown`:
   `claude mcp add --transport stdio Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`
4. Restart Claude (`/exit`, then `claude` in `~/RobloxTown`) and type `/mcp`: `Roblox_Studio` should be connected.
5. Check it: ask "list what's in workspace.Town.Sets". In Studio, **Assistant** > **...** > **Manage MCP
   Servers** shows the connection.

Note: a connected client can read and change any place you open in Studio, so only connect Claude.
