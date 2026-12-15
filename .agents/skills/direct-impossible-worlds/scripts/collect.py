"""Index a curated production delivery for Astra's Drive upload. Python 3.10+."""
import argparse
from pathlib import Path
import hashlib
import json
import re
import subprocess

CATEGORIES = {"renders","rigs","scenes","props","textures","audio","previews","scripts","captions","animation","edit","graphics","music","sfx","models","materials","lighting","fonts","cameras","references-created"}
EXT = set("mp4 mov webm blend fbx gltf glb obj mtl bin abc usd usdc usda usdz dae ply stl bvh png jpg jpeg webp svg tif tiff exr hdr psd kra gif wav aac mp3 m4a ogg flac mid py js md txt csv json tsv srt vtt ass edl xml fcpxml kdenlive drp prproj aep otio blendfile ttf otf pdf".split())
BLOCK = {"replica","stems","voice-replica","1.7b-base","settings.json","credentials.json","token.json","node_modules","__pycache__","mix.wav","wide.wav","speaker.onnx"}

BROWSER_THRESHOLD = 100_000_000

def upload_method(size_bytes):
    """Select the transport for one file using decimal MB."""
    return "browser" if size_bytes >= BROWSER_THRESHOLD else "connector"

def check(ok, why):
    if not ok:
        raise SystemExit(why)

def index(root, assets_only=False):
    check(root.is_dir() and not root.is_symlink(),"Choose one curated delivery directory.")
    files = []
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root)
        check(not p.is_symlink(), f'Symlink rejected: {rel}')
        if rel.as_posix() == 'manifest.json':
            continue
        check(rel.parts[0] in CATEGORIES, f'Unexpected delivery category: {rel}')
        check(not any(x.startswith('.') or x.lower() in BLOCK or re.search(r'(?i)^(ref[0-4]\.wav|.*(?:secret|credential|api[_-]?key).*)$',x) for x in rel.parts), f'Private or cache file: {rel}')
        if p.is_dir():
            continue
        check(p.is_file() and p.suffix.lower()[1:] in EXT and p.stat().st_size, f'Unsupported or empty: {rel}')
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''):
                h.update(block)
        item=dict(path=rel.as_posix(),bytes=p.stat().st_size,sha256=h.hexdigest())
        item['upload_method'] = upload_method(item['bytes'])
        if rel.parts[0]=='renders' and p.suffix.lower()=='.mp4':
            meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                'stream=codec_type,codec_name,width,height,avg_frame_rate:format=duration,format_name','-of','json',str(p)]))
            check('mp4' in meta['format']['format_name'] and float(meta['format']['duration'])>0 and
                any(s['codec_type']=='video' for s in meta['streams']),f'Invalid MP4: {rel}')
            item['video']=meta
        files.append(item)
    check(files and (assets_only or any('video' in f for f in files)), 'Missing finished MP4 under renders/. Use --assets-only for a non-video job.')
    manifest={'version':2,'files':files}
    dest=root/'manifest.json'
    data=json.dumps(manifest,indent=2,ensure_ascii=False)+'\n'
    check(not dest.exists() or dest.read_text()==data,'Delivery changed. Create a new revision directory.')
    if not dest.exists():
        dest.write_text(data,encoding='utf-8')
    print(data)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory',type=Path)
    ap.add_argument('--assets-only',action='store_true')
    args=ap.parse_args()
    index(args.directory,args.assets_only)
