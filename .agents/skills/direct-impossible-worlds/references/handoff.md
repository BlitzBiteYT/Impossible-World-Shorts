# Production handoff and timing

## Choose the level of output

Respect requested output first. For a full production package, supply the following as convenient sections or files. Deliver the materials themselves, filled with the actual episode. Keep headings, speaker labels, performance notes and timecodes out of the clean spoken text. Use seconds from start or non-drop 30 fps timecode HH:MM:SS:FF and name the convention.

1. **Creative brief.** Short title, one-line law, audience promise, chosen emotion, runtime, deliverable type. Lock the everyday custom, child’s desire, price and token in a copy for the production team.
2. **Voice.** Clean narration, then a separate read sheet with pronunciation of names, stress words, soft replies, energy transitions and one decisive contact. Count words and estimate time or use measured audio. State the actual basis.
3. **Visual continuity.** Exact original cast descriptions with identifying color and shape, proportions, costume, prop ownership, expression range. Show a short set map in words with anchors, travel direction and camera side. Record lighting, memory look, palette, aspect, fps, and which evidence needs graphics.
4. **Beat map.** For each story turn give in, out, what changes, which spoken phrase unlocks it, essential picture, sound and continuity consequence. A full episode can group its 18–20 beats into ten phases.
5. **Shot list.** For a full shot-by-shot handoff cover the entire runtime with one concrete row per camera view. No “repeat for the rest.” Give in/out or frame count, beat ID, exact voice fragment, delivery, shot size and angle, single action, lens or camera move, subject and prop state, cut motivation and audio cue. Use a table or file for long outputs. Indicate continuous score or held tone explicitly where appropriate. Mark exact accent frames inside a shot for a physical event.
6. **Generation and post.** Supply a reusable world description and shot prompts as requested. Include text placement, score A and B directions, one pivot time, physical sound vs voiced effect, export settings and QC results. If the next tool receives just one prompt at a time, expand IDs into descriptions in each prompt.
7. **Timing summary.** Word count, actual or projected runtime, WPM, planned shots, mean duration, opening length and any intentional exceptions. When no audio exists, all word-level cues are working estimates.

For visual prompts spell out the six rigid dimensions, cylinder head, decal state, hair, garment bands, contact and pose from [R6 direction](r6.md). Include the prohibition on creator-branded headwear and lookalikes. In a workspace with this skill use the bundled builder and the [private V3 Full workflow](voice.md) for voiced English video. For a separate system, specify the requirements in words. Exact V3 audio requires authorized local access to the private package or a supplied rendered stem. Never embed recordings or conditioning transcripts in prompts.

## Check action time separately from speech time

A three-word line can fit inside one second while its three physical consequences cannot. Show the hand beginning the transfer under the preceding sentence. Land the change of owner on the short line. Prove the new state in the next wide shot. If a shot asks for three actions, a camera spin and a text insert in 30 frames, split it or remove actions. Give every consequential contact enough frames to be recognized. Use the same test when giving another AI a fixed-duration prompt. Count the actual spoken words and check section lengths as well as the total.

## Optional offline compiler

Use a standard Python 3 interpreter when available. From the skill directory run the following example, substituting an empty output folder outside the skill. For production substitute the newly authored episode for the example. Omit the seconds flag for open duration.

```sh
python3 scripts/cutplan.py references/short.tsv /path/to/new-output --fps 30 --seconds 25 --keep Dad --keep Mom
```

Write a UTF-8 tab-separated file with exactly this lowercase header. Keep exactly one row per shot, no embedded tabs or newlines, no surrounding field quotes required. Preserve dialogue quotation marks literally.

```text
frames	beat	voice	picture	sound	words
45	B01	Light, local	Wide low. Level on an enormous painted mitten moving right.	Opening motif.	In this town, winter fits inside
48	B01	Land on drawer.	High insert. Orange cuff shuts a frosted drawer at f35.	Tiny wood knock.	our third kitchen drawer.
```

- **frames** is the length of this view in positive whole frames. Time starts at zero and out points are exclusive. At 30 fps a complete 165-second cut is 4,950 frames. Enter the same beat value on all consecutive shots in a beat. Record a pose change or a flash inside one held shot in the picture cell.
- **voice** is direction. **words** is the exact spoken fragment. Leave only the final cell empty for a silent shot, preserving the last tab. Do not pad frames by repeating narration. Keep a numeric string spoken as multiple words spelled out when counting their cost. Write directions as prose.
- **picture** and **sound** give explicit camera, contact, visual state and audio instructions. Put long generation prompts in a second document keyed to shot ID.
- The command writes voice.txt, edit.tsv with cumulative frame and timecode ranges, timing.txt with diagnostics, draft-words.tsv with estimated word spans, draft.srt and draft.ass. The latter styles bold white single words around 70% height with a black outline. Add --keep once per case-sensitive name or acronym. The cue weights account roughly for token length inside each shot. These are guide tracks. Spacing and the pace flags never prove real performance.
- For an actual recorded take, supply measured word boundaries in a new UTF-8 tab-separated file with start, end, word as its header. Use seconds from zero, one positive nonoverlapping interval per token, preserving the exact case, sequence and tokenization of draft-words.tsv. Reconcile insertions, hyphens, numbers, long gaps and pickups with the take. Rerun with --alignment /path/to/recorded.tsv and a new destination. This creates aligned versions rounded to frames. The compiler cannot listen to or verify a recording. Review moved onsets and reposition cues that cover clues in the editor.
- Do not present working estimates as synchronized captions. For actual timing, monitor the export. A sample rate or fps change may require a fresh pass. Use SRT when styling is controlled elsewhere, ASS for a styled preview. Do not burn both onto one picture.

## Without code

Count the spoken words. Multiply by 60 and divide by the target WPM. Reserve 3–5 s for the first rule. Distribute remaining time by estimated speech plus deliberate emphasis. Round cumulative end times to frame boundaries, then subtract adjacent boundaries for each shot's duration. Check the last out equals the requested length. Split the exact speech over the shot list once, never duplicating words across a cut. Estimate each caption onset within its shot by syllable load. Retime to the voice before calling it final.

## Send to another AI

When the user requests a transferable prompt or another system cannot open the skill, return one continuous copyable instruction block. A complete portable prompt must work cold. State the job, original subject, runtime, language, chosen suspense shape, story construction, wording, narrator direction, visual constants, exact opening treatment, movement, shot pacing, captions, two music layers, cue policy, output fields, quality tests and one short fresh example. Include any existing character or script constraints directly in the block. Expand every external name or reference into its own sufficient description. Remove file paths, commands, dependencies, source names, style labels that need prior knowledge and references to this conversation. For a reusable version, use editable fields with defaults. Do not imply the receiving model can generate media it cannot produce.
