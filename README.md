# Impossible World Shorts

Create original vertical animated stories about a child living under one unusual rule. This repository includes two agent skills, an R6 actor generator, examples, a shot and caption compiler, a private voice integration and an asset delivery workflow.

## Create assets

In Astra, open this repository and describe the assets you want. For example, “Make four original R6 town residents.” The [asset generator](.agents/skills/build-iws-assets/SKILL.md) handles references, modeling, PNG sheets, Blender checks and delivery. Use `$build-iws-assets` to select it explicitly. Add “local only” to skip Drive delivery. Blender and a connected Drive account are needed for the full workflow.

## Create a short

Open this repository in an agent workspace. Astra can follow [AGENTS.md](AGENTS.md). Other agents can load [SKILL.md](.agents/skills/direct-impossible-worlds/SKILL.md) directly.

> Use $direct-impossible-worlds. Invent a new world rule and make a five-second opening with a distinct bareheaded child. Render 150 frames at 1080 × 1920 and 30 fps. Use the configured Full V3 voice. Save the editable assets and MP4 to my configured Google Drive folder and return verified links.

The [R6 guide](.agents/skills/direct-impossible-worlds/references/r6.md) includes Blender commands, expressions and motion examples. The [story](.agents/skills/direct-impossible-worlds/references/story.md), [picture](.agents/skills/direct-impossible-worlds/references/picture.md) and [editing](.agents/skills/direct-impossible-worlds/references/edit.md) guides also work for text and storyboarding.

## Private configuration

- **Voice** — Use the owner's installed Full V3 pack or set IWS_VOICE_ASSETS to its private assets directory. Follow the [voice guide](.agents/skills/direct-impossible-worlds/references/voice.md). Initial setup downloads approximately 4.54 GB of public Qwen weights and reuses them on later runs. The reference recordings and speaker model are excluded from this public repository.
- **Drive** — Connect Google Drive in the agent workspace. Supply an authorized destination there or set IWS_DRIVE_FOLDER_ID in the private runtime environment. Keep folder links and credentials out of Git. The agent performs uploads when it runs a production job. Upload each file below 100 MB through the Drive connector. At 100 MB (100,000,000 bytes) or more, use Google Drive in an authenticated browser. Verify both routes through Drive metadata. No background service is required.
- **Delivery** — Follow the [collection guide](.agents/skills/direct-impossible-worlds/references/delivery.md). Python 3.10+ and FFprobe index each curated delivery. Use a new project folder per version. The finished MP4 stays independently playable alongside editable files.

## Local checks

Run from the repository root with an unused output directory. The first command compiles a 25-second example ledger. The second indexes a curated delivery that already contains a finished MP4 under renders/.

```sh
SKILL="$PWD/.agents/skills/direct-impossible-worlds"
python3 "$SKILL/scripts/cutplan.py" "$SKILL/references/short.tsv" /tmp/iws-edit --fps 30 --seconds 25
python3 "$SKILL/scripts/collect.py" /path/to/curated-delivery
```
