"""Provision the private Full V3 narrator once, render original text, or audit a take."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import wave

def private_assets():
    configured = os.getenv("IWS_VOICE_ASSETS")
    if configured:
        return Path(configured).expanduser().resolve()
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")
    for manifest in (home/"skills/remote-skills").glob("skill-*/SKILL.md"):
        if "name: direct-impossible-worlds" in manifest.read_text().splitlines() and (manifest.parent/"assets/Voice-Replica-V3-Full-FirstRun.zip").is_file():
            return manifest.parent/"assets"
    return Path.home()/".local/share/impossible-worlds/voice"

ASSETS = private_assets()
SKILL_DIR = Path(__file__).resolve().parents[1]
ARCHIVE = ASSETS / "Voice-Replica-V3-Full-FirstRun.zip"
SHA = "5bad930ff4b2415b7f512a3b922dadec901e76a20c972546c1bffb267a59b425"
FULL = "8d2b11c86ae9aacd09b3e502e0d6af5a70b4c2ad5e21df34e286ccbbb86500fc"
SCORER = "7bb2f06e9df17cdf1ef14ee8a15ab08ed28e8d0ef5054ee135741560df2ec068"
WEIGHTS = ("1.7B-Base/model.safetensors", "1.7B-Base/speech_tokenizer/model.safetensors")

def require(test, message):
    if not test:
        raise SystemExit(message)

def digest(file):
    with file.open('rb') as handle:
        h = hashlib.sha256()
        for block in iter(lambda: handle.read(4*1024*1024), b''):
            h.update(block)
        return h.hexdigest()

def samples(path, rate=24000):
    with wave.open(str(path), "rb") as wav:
        require((wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) ==
                (rate, 1, 2), f"Expected {rate} Hz mono PCM16 in {path}")
        n = wav.getnframes()
        pcm = wav.readframes(n)
        require(n and len(pcm) == 2*n and any(pcm), f"Truncated or empty recording in {path}")
        return n

def prepare(dest, source):
    dest = dest.resolve()
    require(not dest.is_relative_to(SKILL_DIR), "Choose a private folder outside this skill.")
    require(not dest.exists(), "Choose a new workspace or run setup to reuse a prepared one.")
    require(source.is_file(), f"Missing Full V3 archive at {source}")
    fingerprint = digest(source)
    require(fingerprint in (SHA, FULL), "Expected the bundled Full first-run ZIP or original Full V3 ZIP.")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        base = Path(tmp)
        root = base / 'Replica'
        with ZipFile(source) as arc:
            for entry in arc.infolist():
                path = (base / entry.filename).resolve()
                require(path.is_relative_to(root) and (entry.external_attr >> 28) != 10,
                        "Unexpected path in archive")
            arc.extractall(base)
        if fingerprint == SHA:
            shutil.copyfile(ASSETS/'speaker.onnx', root/'speaker.onnx')
        require(digest(root/'speaker.onnx') == SCORER, "Speaker model checksum mismatch")
        for name in ('improve/mix', 'v3/wide'):
            require((root / (name+'.txt')).read_text(encoding='utf8').strip(), "Missing transcript")
            print(name, round(samples(root / (name+'.wav'))/24000, 3), "s")
        for i in range(5):
            samples(root / f'voice/ref{i}.wav', 44100)
        stems = list((root/'voice/stems').glob('*.wav'))
        require(len(stems)==5 and all(p.stat().st_size>0 for p in stems), 'Missing full stems')
        require(samples(root/'examples/The-Key-v3-30s.wav') == 720000, "Check demo length")
        (base/'.full-v3').write_text(fingerprint)
        base.rename(dest)
    print("Verified Full V3 archive, five stems, two profiles, EQ references, scoring model and example.")

def setup(dest, source, cache):
    dest = dest.resolve()
    if not dest.exists():
        prepare(dest,source)
    marker = dest/'.full-v3'
    require(marker.is_file() and marker.read_text() in (SHA,FULL),
            'Choose an unused private directory or a verified Full V3 cache. Keep old takes separate.')
    root = dest/'Replica'
    # Pin bundled code even when reusing a user-writable cache.
    require(ARCHIVE.is_file() and digest(ARCHIVE)==SHA, 'Reinstall the intact Full V3 package.')
    with ZipFile(ARCHIVE) as original:
        for name in original.namelist():
            if name.endswith(('.py','.txt','.json','.wav','.npy')):
                f = dest/name
                require(f.is_file() and digest(f)==hashlib.sha256(original.read(name)).hexdigest(),
                        f'Changed or missing asset {name}. Use a clean cache.')
    if cache:
        for rel in WEIGHTS:
            f = root/rel
            existing = cache.resolve()/rel
            if not f.exists() and existing.is_file():
                shutil.copyfile(existing,f)
    py = root/'.venv/bin/python'
    def run(*argv):
        subprocess.run(list(map(str,argv)),cwd=root,check=True)
    if not py.exists() or not (dest/'.deps-ok').exists():
        require(shutil.which('uv'), 'Install uv to create the Python 3.12 runtime.')
        if not py.exists():
            run('uv','venv','--python','3.12','.venv')
        run('uv','pip','install','--python',py,'--extra-index-url',
            'https://download.pytorch.org/whl/cpu','-r','requirements.txt')
        run('uv','pip','check','--python',py)
        (dest/'.deps-ok').touch()
    if not all((root/w).exists() for w in WEIGHTS):
        require(shutil.which('curl'), 'Install curl or supply verified local weights.')
        print('First use: downloading missing public Qwen3-TTS weights (up to 4.54 GB).',flush=True)
    run(py,'fetch.py','--scoring')
    print('Full V3 ready in',root,flush=True)
    return py

def audit(folder, seconds):
    cfg = json.loads((folder/'settings.json').read_text())
    lines = cfg['lines']
    require(lines and cfg['profile'] in ('mix','wide'), "Check settings.json")
    count = 0
    for i, line in enumerate(lines):
        n = samples(folder / f'{i+1:03}.wav')
        require(abs(n - line['duration']*24000) < 1, "Duration mismatch at line "+str(i+1))
        if i:
            count += 24 * cfg['gap_ms']
        print(f"Line {i+1} at {count/24000:.3f}s, {n/24000:.3f}s long, seed {line['seed']}")
        count += n
    length = samples(folder / 'narration.wav')
    require(length == count, "Master length disagrees with passages and pauses")
    print(f"{cfg['profile']}, {length/24000:.4f}s, {length/800:.2f} frames at 30 fps")
    if seconds is not None:
        print(f"Remaining before picture end {(seconds-length/24000)*1000:.1f} ms")
        require(length <= round(seconds*24000), "Overrun. Shorten pauses, rewrite or rerender. Keep the last syllable.")
    print("Check spoken words, pitch, final consonants and alignment by ear.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    for action in ('prepare','setup','render','audit'):
        cmd = actions.add_parser(action)
        cmd.add_argument('folder',type=Path)
        if action!='audit':
            cmd.add_argument('--archive', type=Path, default=ARCHIVE)
        if action in ('setup','render'):
            cmd.add_argument('--weights-from',type=Path,help='Existing Replica directory containing 1.7B-Base')
        if action in ('render','audit'):
            cmd.add_argument('--seconds', type=float)
        if action=='render':
            cmd.add_argument('script',type=Path)
            cmd.add_argument('output',type=Path)
            cmd.add_argument('--profile',choices=['mix','wide'],default='mix')
            cmd.add_argument('--seed',type=int,default=125)
            cmd.add_argument('--temperature',type=float,default=.8)
            cmd.add_argument('--gap-ms',type=int,default=140)
            cmd.add_argument('--bf16',action='store_true')
    a = parser.parse_args()
    if a.action == 'prepare':
        prepare(a.folder,a.archive)
    elif a.action=='audit':
        audit(a.folder,a.seconds)
    else:
        if a.action=='render':
            require(a.script.is_file() and not a.output.exists(),'Supply a text file and a new take folder.')
            require(not a.output.resolve().is_relative_to(SKILL_DIR),'Keep output outside the skill.')
            lines=[x for x in a.script.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
            require(lines and all(len(line.split())<=55 for line in lines),'Use 1–55 words per passage.')
        py = setup(a.folder,a.archive,a.weights_from)
        if a.action=='render':
            command = [str(py),'speak.py',str(a.script.resolve()),str(a.output.resolve()),
                       '--profile',a.profile,'--seed',str(a.seed),'--temperature',str(a.temperature),
                       '--gap-ms',str(a.gap_ms)]
            if a.bf16:
                command.append('--bf16')
            subprocess.run(command, cwd=py.parents[2],check=True)
            audit(a.output,a.seconds)
