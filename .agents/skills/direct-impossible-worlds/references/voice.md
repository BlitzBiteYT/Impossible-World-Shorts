# Voice Replica V3 Full · English production

Use this voice for every English narrated video, including tests, unless the user chooses a different narrator or silent output. Do not download models for text-only work. English is hardcoded in this renderer. Keep character replies in the same voice. Do not send voice recordings to hosted inference or include the source package, transcripts, settings, or stems in client exports. Keep the voice pack private. This public checkout contains code and guides only.

## First voiced job in a workspace

Resolve the separately supplied private pack before the first audio job. The helper looks at IWS_VOICE_ASSETS, then a matching personal installation under CODEX_HOME, then ~/.local/share/impossible-worlds/voice. The directory must contain Voice-Replica-V3-Full-FirstRun.zip and speaker.onnx. If no local copy exists and the owner has granted access to their files, locate the private Impossible-World-Shorts-Qwen-V3-Full.zip in their workspace and extract just those two files from direct-impossible-worlds/assets/ into that private directory. Never copy private data into source control or the results folder. If missing, tell the user which files are needed. Do not silently substitute a voice.

Run the setup yourself. Check for the existing Full V3 cache first. Use an absolute, private, writable path outside the skill, stable across jobs. Use the same WORK each time. Use an unused take directory for each performance. Set SKILL to the absolute directory containing SKILL.md. The sample commands assume the current directory is the production project and contains the newly written story.txt.

```sh
WORK="${XDG_CACHE_HOME:-$HOME/.cache}/impossible-worlds/qwen-full-v3"
python3 "$SKILL/scripts/voice.py" render "$WORK" "$PWD/story.txt" "$PWD/take1"
```

For a five-second test append --seconds 5. An overrun returns an error and keeps the WAV for inspection. To prepare ahead while authoring a longer episode run the following once. The render command also performs this setup when necessary.

```sh
python3 "$SKILL/scripts/voice.py" setup "$WORK"
```

1. Use Linux x86-64, a CPU supporting BF16, Python 3.12, uv and curl. Allow roughly 10 GiB free disk and preferably 16 GiB RAM. FFmpeg is used for scoring and mixing. Install SoX if available. A missing SoX warning alone did not prevent the tested WAV generation. Flash attention is optional for this CPU path.
2. The helper verifies the private package, extracts it with restrictive directory permissions, restores the bundled speaker model, creates a local virtual environment, installs pinned dependencies and checks the installation. Never execute the archived batch experiments for a normal episode.
3. **On first use download the two missing public weights.** The helper runs the included fetch.py --scoring under the local Python. It downloads Qwen3-TTS-12Hz-1.7B-Base and its speech tokenizer from Hugging Face at revision fd4b254389122332181a7c3db7f27e918eec64e3, about 4.54 GB total. It verifies all three SHA-256 hashes. A normal first run also needs access to the Python package indexes. Keep downloads in WORK/Replica. Do not store weights in the installed skill. Never send voice data in a download request.
4. Subsequent runs verify local files and skip completed downloads and installs. Inference is local and offline. A new ephemeral workspace may need setup again. Wait for the actual take before finalizing edit timing. Use take1/narration.wav as the spoken track, then align captions, action and score to its measured performance.
5. If interrupted, rerun with the same WORK. The fetcher resumes partial transfers where the server supports it. Do not bypass a failed checksum. Quarantine a corrupted partial file before retrying. Keep the working cache private. When runtime or network access truly prevents synthesis, identify the blocker and preserve the clean script and timing plan. Never substitute a generic narrator or pass off a reference example as a newly generated take.

## Full archive and offline options

This first-run edition restores the user's Voice-Replica-V3-Full.zip content. The separate personal edition supplies 94 files in Voice-Replica-V3-Full-FirstRun.zip plus the verification model speaker.onnx. The two large Qwen files are fetched on demand. It includes all five full narration stems, five EQ reference openings, archived takes, setup code, license, model configuration, example and paired voice prompts. Keep improve/mix.wav with improve/mix.txt and v3/wide.wav with v3/wide.txt. Neither the examples nor the stems are new narration. This is a reference-conditioned voice.

With the private pack configured, when the original full ZIP is already available append --archive "/absolute/path/Voice-Replica-V3-Full.zip" to setup with a new WORK. The helper verifies the original SHA-256 and extracts both weights directly. When an existing extracted Replica folder is available instead, append --weights-from "/absolute/path/Replica" to reuse its two weights. The weights are checked against the pinned hashes in both cases. Python dependencies still need to be installed or cached. The old portable directory is not a valid Full cache. Keep prior takes intact and choose a new location.

## Record

Write fresh English spoken words only to story.txt in the project. UTF-8, one coherent passage per line. Prefer 15–23 words, range 1–55. Spell out numbers and abbreviations for pronunciation. Keep related short sentences together. Each line resets context and adds a gap before the next. Avoid breaks at camera cuts and caption boundaries. Keep directions out of the text. Use phrasing and punctuation to control the local storyteller's delivery.

The default is mix, seed 125, temperature 0.8, gap 140 ms. For another take use the same workspace and a new destination.

```sh
python3 "$SKILL/scripts/voice.py" render "$WORK" "$PWD/story.txt" "$PWD/take2" --profile wide --seed 467 --temperature 0.74 --gap-ms 140
```

If the INT8 operator is unavailable, retry in a fresh folder with --bf16 on capable hardware. Render the script in one run to share model loading. The outputs are numbered dry WAVs, settings.json and the mastered narration.wav at 24 kHz mono. Use the latter for the mix. Keep settings private. Seed for passage i counting from zero is base + 16i. Retain that seed for a single-line pickup when desired. Vary seed before changing profile. Select by ear for tone, diction, lead-in, ending and continuity. Avoid changing voices halfway through a sentence.

## Time to picture

- At five seconds start with one 15–20 word hook on one line. A single line adds no inter-line gap. Run the audit with --seconds 5. The hard limit is 120,000 samples at 24 kHz, or 150 frames at 30 fps. Aim to land the final consonant before the cut. Trim genuine outer silence, shorten the copy or rerender if the line overflows. Use the remaining frames for the visible result and score. Never pad with more speech just to fill time.
- For an episode, measure every passage and total runtime. The helper checks the raw joined length against the line durations and gaps. Its times indicate file boundaries only. Listen to the final word of every line, mark actual spoken onsets, and place captions and contact frames from the approved master. If adjusting pauses after generation, measure again. For pickups match level and crossfade in quiet handles, then recheck sync.
- The renderer already applies reference-based EQ once. Avoid stacking that process. Keep narration centered and clear over score. Resample the approved stem once for the final mix if needed. Listen on phone speakers at normal speed with and without music. Reject missing words, repeated fragments, metallic tails, drift into a new vocal register or long empty lead-ins.
- For diagnosis only, from WORK/Replica run .venv/bin/python rebuild.py to compare archived takes with the supplied 30-second V3 example. This requires the audio dependencies but no model weights. A matching PCM result verifies restoration, not novel synthesis. Further recovery details are in the extracted START_HERE.md and PROJECT.md.
