# Blokko Hero HQ (v1)

A small, free Roblox game for the Blokko channel. It is two things at once:

1. **A hangout game.** Brightville has a town plaza (with a stadium edge, a giant screen and a Ferris wheel) and a school gym (with bleachers, a scoreboard and a climbable rope). Blokko, Max Shine, Gloom and Kai stand around and talk when you use their prompt. A code box gives free rewards: `WRAP26` unlocks **Gloom's Shadow Bat**, a pet that follows you and glows gold when you jump.
   **Glow Quests** give a reason to stay: grab your own spinning gold **Cheer Stars** (+1 Glow each, they come back after 45 s), do quests for Kai, Gloom and Max Shine (+30 Glow each), get Blokko's **Daily Cheer** (+25 Glow, the "Day N" streak pauses on missed days and never resets) and find 2 hidden secrets (+20 Glow each). Glow fills a bar at the bottom of the screen and levels your pet from 1 (gray) to 5 ("Fully Cheered" gold aura).
2. **A film set.** `CameraRig` has named, repeatable camera moves for recording smooth in-engine shots.

Kid-safe: no combat, no purchases, no chat features added, no personal info collected.

## Project layout

```
default.project.json            Rojo project (what goes where in the place)
src/shared/    -> ReplicatedStorage.Shared
  Layout.luau                   every important position + the colour palette
  Items.luau                    the collectable items (4 Collection slots)
  PetModels.luau                builds pets from parts (Shadow Bat)
  Geometry.luau                 triangle/star helpers made of WedgeParts
  Glow.luau                     Glow levels, reward amounts, hourly cap
  Quests.luau                   the Glow Quests (text, counts, rewards, chapters)
  QuestSpots.luau               ONE table of star / quest item / secret positions
src/server/    -> ServerScriptService.HeroHQ
  Main.server.luau              entry point
  WorldBuilder.luau             builds Brightville from code (lighting, ground, streets, plaza floor, buildings, stadium, gym)
  RigBuilder.luau               builds R6 rigs + part accessories
  NPCs.luau                     the four characters, their lines and idle animations
  DataService.luau              "PlayerData" DataStore (owned items, used codes, equipped pet)
  CodeService.luau              "Codes" DataStore lookups, validation, rate limiting
  PetService.luau               pet spawning, smooth follow, jump glow
  RateLimiter.luau
  games/GlowService.luau        Glow Quests remotes, granting Glow, pet glow refresh
  games/StarService.luau        Cheer Stars (server checks)
  games/QuestService.luau       NPC quests, Daily Cheer, hidden secrets, chapter unlocks
src/client/    -> StarterPlayerScripts.HeroHQClient
  HUD.client.luau               CODES / COLLECTION / PET buttons and panels
  PetClient.client.luau         pet bob + jump signal
  GlowQuests.client.luau        stars, quest items, markers, Glow bar, quest tracker, cards
  WorldFX.client.luau           Ferris wheel spin, screen ticker, glove counter
src/filmset/   -> ReplicatedStorage.FilmSet
  CameraRig.luau                Studio-only preset camera shots
tools/codes.sh                  add/read/list codes through Open Cloud
```

The Workspace in the project only holds `Ground` and `SpawnLocation`. The rest of the map is built by `WorldBuilder` when the server starts.

## Build

```bash
cargo install rojo --locked        # Rojo 7.8.x
cd roblox-shorts/roblox/hero_hq
rojo build default.project.json -o /home/user/hero_hq_build/hero_hq.rbxl
```

Keep built `.rbxl` files out of the repo; `.gitignore` already ignores them.

## Sync into Studio with the Rojo plugin

1. Install the Rojo CLI on your PC. Pick one:
   - `cargo install rojo --locked`, or
   - download it from the Rojo GitHub releases, or
   - use a toolchain manager such as Rokit or Aftman.
2. Install the **Rojo** Studio plugin. Its version must match the CLI (7.8.x). Run `rojo plugin install`, or get the plugin "Rojo" by rojo-rbx from the Creator Store.
3. In Studio, open the Blokko Hero HQ place: File, then New, then Baseplate. If it's already published, open it from your games.
4. In a terminal, in this folder, run `rojo serve`.
5. In Studio, open the Plugins tab, click Rojo, then Connect (localhost:34872). The scripts, remotes, Ground and SpawnLocation appear, and they stay in sync while `rojo serve` runs.
6. Delete the template `Baseplate` part if the place has one, since `Ground` replaces it.
7. Press Play. You should see Brightville and the four NPCs. The Output should say `[HeroHQ] Brightville is ready.`

Instead of steps 4–5, you can open `hero_hq.rbxl` directly in Studio: File, then Open from File.

### Optional: bake the map into the place
The map is built at runtime. You can also build it in Edit mode and save it, so it shows while you edit and you can move things by hand. Run this in the command bar (View, then Command Bar):

```lua
require(game.ServerScriptService.HeroHQ.WorldBuilder).build()
require(game.ServerScriptService.HeroHQ.NPCs).build()
```

Both builders skip anything that already exists: `workspace.Brightville`, and each NPC in `workspace.HeroNPCs`. That means your hand edits are kept. To rebuild from scratch, delete those folders. Rojo leaves baked instances alone, because only `Ground` and `SpawnLocation` are managed in Workspace.

## Studio settings (one time, in Game Settings)

- **Security:** turn on *Enable Studio Access to API Services*, so DataStores work while testing. Without it the game still runs: `WRAP26` still works from the built-in default table, but progress isn't saved. The player sees a note about this.
- **Avatar:** any type works. The NPCs are R6; the pet attaches to any avatar's HumanoidRootPart.
- **Communication:** v1 adds no chat features. Roblox's default text chat is controlled by Roblox's own age and parental settings. You can turn it off with `TextChatService` → `ChatWindowConfiguration.Enabled = false` if you prefer.
- **Maturity questionnaire** (on create.roblox.com): answer it honestly. There's no violence, no blood and no purchases.

## Publish

**First time (must be done in Studio, to create the experience):**
File, then Publish to Roblox, and name it "Blokko Hero HQ". Then on create.roblox.com:
- add the description, icon and thumbnails
- fill in the maturity questionnaire
- set the experience to **Public**

Note the **Universe ID** (the experience's ID) and the **Place ID**. You can copy both from the experience's page on create.roblox.com.

**Later updates (Open Cloud, no Studio needed).** Use an API key with the `universe-places: write` scope:

```bash
rojo build default.project.json -o /home/user/hero_hq_build/hero_hq.rbxl
curl -X POST \
  "https://apis.roblox.com/universes/v1/$UNIVERSE_ID/places/$PLACE_ID/versions?versionType=Published" \
  -H "x-api-key: $ROBLOX_API_KEY" \
  -H "Content-Type: application/octet-stream" \
  --data-binary @/home/user/hero_hq_build/hero_hq.rbxl
```

Use `versionType=Saved` to upload a version without making it live.

Warning: publishing the Rojo build replaces the whole place. Anything you added by hand in Studio but did not put in this project (for example a baked map) will be gone from the live version. You have two options:
- keep making changes in code, or
- publish from Studio after syncing with Rojo.

## Add a new code via Open Cloud (no republish)

Codes live in the DataStore **`Codes`** (default scope `global`):

| key (entry id) | value |
|---|---|
| `WRAP26` | `{"itemId": "ShadowBat", "active": true}` |

A code can give an item, a Glow amount, a quest chapter, or a mix (at least one):

| value | gives |
|---|---|
| `{"itemId": "ShadowBat", "active": true}` | the item |
| `{"glow": 50, "active": true}` | +50 Glow (1–1000) |
| `{"questId": "MaxClick", "glow": 50, "active": true}` | unlocks the quest chapter, plus +50 Glow |
| `{"itemId": "ShadowBat", "glow": 25, "active": true}` | the item, plus +25 Glow |

Rules:
- The key must be UPPERCASE letters and numbers, 3–20 characters.
- `questId` must be a `chapter = true` quest in `src/shared/Quests.luau` (`MaxClick` is the example chapter). An unknown `questId` also says "coming soon" and the code is not marked as used.
- Nothing is given unless every part of the code is valid.
- `itemId` must be an item that exists in `src/shared/Items.luau`. A code for an item that isn't in the game yet tells players "coming soon", and it isn't marked as used.
- A DataStore entry always beats the built-in default table. Setting `"active": false` switches a code off, even `WRAP26`.
- The server caches each code for about 60 seconds, so a change goes live within a minute.

The exact API call (Open Cloud Data Stores v2). It creates the entry, or updates it if it exists. The key needs `universe-datastores.objects:create` and `update`:

```bash
curl -X PATCH \
  "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID/data-stores/Codes/entries/GLOOM?allowMissing=true" \
  -H "x-api-key: $ROBLOX_API_KEY" \
  -H "Content-Type: application/json" \
  --data '{"value": {"itemId": "ShadowBat", "active": true}}'
```

Read it back:

```bash
curl "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID/data-stores/Codes/entries/GLOOM" \
  -H "x-api-key: $ROBLOX_API_KEY"
```

Or use the helper: `tools/codes.sh set $UNIVERSE_ID GLOOM ShadowBat` (also `set-glow`, `set-quest`, `get` and `list`):

```bash
tools/codes.sh set-glow  $UNIVERSE_ID CHEER50 50
tools/codes.sh set-quest $UNIVERSE_ID CLICK26 MaxClick 50
```

If the v2 endpoint is unavailable, the older v1 API works too. It needs a `content-md5` header (base64 MD5 of the exact body):

```bash
BODY='{"itemId":"ShadowBat","active":true}'
MD5=$(printf '%s' "$BODY" | openssl dgst -md5 -binary | base64)
curl -X POST \
  "https://apis.roblox.com/datastores/v1/universes/$UNIVERSE_ID/standard-datastores/datastore/entries/entry?datastoreName=Codes&entryKey=GLOOM" \
  -H "x-api-key: $ROBLOX_API_KEY" \
  -H "Content-Type: application/json" \
  -H "content-md5: $MD5" \
  --data "$BODY"
```

**Order for each episode:**
1. If it's a NEW item: add it to `Items.luau` and add a builder in `PetModels`, then publish. If it's a NEW quest chapter: add it to `Quests.luau` (`chapter = true`) and its spots to `QuestSpots.items`, then publish.
2. Add the code via Open Cloud.
3. Test the code in the live game.
4. Only then put the code in the video and the pinned comment.

Never ask players to subscribe, comment or share to get an item.

## Record shots with the CameraRig

`ReplicatedStorage.FilmSet.CameraRig` isn't used by the game, and it does nothing outside Studio.

1. Press **Play** (F5). The camera needs a client, so use Play rather than Run.
2. In the **Test** tab, switch the view to **Client**, because the command bar runs in the current view.
3. In the command bar:

```lua
local Rig = require(game.ReplicatedStorage.FilmSet.CameraRig)
Rig.list()                                   -- print all shot names + what they are
Rig.hold("TwoShot")                          -- freeze on the first frame to line up
Rig.play("TwoShot")                          -- run it (HUD, prompts and Roblox UI hidden)
Rig.play("PlazaWide", { duration = 12 })     -- slower
Rig.play("PlayerOTS", { duration = 20 })     -- follows you as you walk
Rig.sequence({ "PlazaWide", "TwoShot", "OverShoulder" }, 0.5)
Rig.stop()                                   -- camera back to normal
Rig.bindKeys()                               -- optional: LeftAlt+1..9 play shots, LeftAlt+0 stops
```

Preset shots:

| Name | What it does |
|---|---|
| `PlazaWide` | slow push-in across the plaza |
| `PlazaCrane` | crane up to reveal the plaza |
| `StadiumPan` | arc in front of the stands |
| `ScreenPushIn` | push in on the giant screen |
| `FerrisReveal` | tilt up the Ferris wheel |
| `GymWide` | wide dolly across the gym |
| `GymBleachers` | tracking shot along the bleachers |
| `ScoreboardLookUp` | low angle on the scoreboard |
| `RopeTiltUp` | tilt up the rope |
| `TwoShot` | Max Shine and Gloom together |
| `OverShoulder` | over Gloom's shoulder onto Max |
| `OverShoulderReverse` | over Max's shoulder onto Gloom |
| `KaiHero` | low-angle push-in on Kai |
| `BlokkoHello` | arc around Blokko |
| `PlayerOTS` | over your own shoulder, following you |
| `PlayerFront` | camera stays in front of you as you walk toward it |
| `PetOrbit` | orbit your pet |

Options:
- `duration`, `fov`, `easing` (an `Enum.EasingStyle`) and `loop`
- `keepHud = true` to leave the UI visible
- `hideSelf = true` to hide your own avatar

To add a shot, add an entry to `CameraRig.shots`. The positions come from `Layout.luau`, so shots follow the map if you move things there.

Recording tips:
- Use a screen recorder (for example OBS) on the Studio viewport.
- Crop out the Roblox top-bar buttons, which can't be hidden by script.
- Studio caches modules required from the command bar. After you edit `CameraRig.luau`, stop and press Play again.

## Data and privacy

- `PlayerData` key `player_<UserId>` stores only `owned`, `redeemed`, `equipped`, a schema number (now 2), and the Glow Quests progress: `glow`, `questsDone`, `questStep`, `found`, `unlocked` and `daily` (`{day, streak}`). Schema 1 saves are migrated on load by filling in the defaults.
- Saves merge, so they never wipe data. Every DataStore call is wrapped in `pcall` with retries.
- Glow Quests anti-cheat: the client only says "I reached star 7 / item 3 / secret X"; the server checks range (10 studs), respawn time, order, a 2 s gap between quest steps, at most 40 stars a minute and 1,500 star Glow per session-hour. Every remote is rate limited.
- If Roblox sends a "Right to Erasure" request for a user, delete that key:

```bash
curl -X DELETE \
  "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID/data-stores/PlayerData/entries/player_$USER_ID" \
  -H "x-api-key: $ROBLOX_API_KEY"
```
