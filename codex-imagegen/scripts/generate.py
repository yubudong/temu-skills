#!/usr/bin/env python3
"""Invoke Codex and collect one image from its exact new thread. No session scans."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile


def thread_id(events):
    ids = set()
    completed = False
    for line in events.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get('type') == 'thread.started':
            value = event.get('thread_id', '')
            if not re.fullmatch(r'[A-Za-z0-9_-]+', value):
                raise ValueError('Invalid thread id')
            ids.add(value)
        if event.get('type') in ('turn.failed', 'error'):
            raise ValueError('Codex reported a failed turn; inspect task logs')
        completed |= event.get('type') == 'turn.completed'
    if len(ids) != 1 or not completed:
        raise ValueError('Expected exactly one thread and a completed turn')
    return ids.pop()


def collect(home, tid, output):
    from PIL import Image
    base = home / 'generated_images'
    folder = base / tid
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError('No verified thread image directory; current Codex storage may differ')
    candidates = []
    for p in folder.rglob('*'):
        if p.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
            continue
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(folder.resolve()):
            continue
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            im.load()
            candidates.append((p, im.format, im.size))
    if len(candidates) != 1:
        raise ValueError(f'Expected one image in this thread, found {len(candidates)}; do not guess')
    src, fmt, size = candidates[0]
    ext = {'PNG': '.png', 'JPEG': '.jpg', 'WEBP': '.webp'}.get(fmt)
    if not ext:
        raise ValueError('Unsupported actual image format')
    dest = output.with_suffix(ext)
    if dest.exists():
        raise ValueError('Output already exists; choose a new path')
    data = src.read_bytes()
    fd, tmp = tempfile.mkstemp(prefix='.image-', dir=dest.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, dest)  # atomic, fails rather than replacing an existing destination
    finally:
        Path(tmp).unlink(missing_ok=True)
    return dict(path=str(dest), source=str(src), format=fmt, width=size[0], height=size[1],
                bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prompt-file', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--ref', action='append', default=[])
    parser.add_argument('--timeout-sec', type=int, default=600)
    args = parser.parse_args()
    from PIL import Image  # validate dependency before starting a paid/limited task
    codex = shutil.which('codex')
    if not codex:
        raise ValueError('codex is not on PATH')
    if args.timeout_sec <= 0:
        raise ValueError('Timeout must be positive')
    prompt = Path(args.prompt_file).expanduser().resolve().read_text()
    if not prompt.strip():
        raise ValueError('Empty prompt')
    out = Path(args.out).expanduser().resolve()
    if out.exists():
        raise ValueError('Output already exists')
    refs = [Path(p).expanduser().resolve() for p in args.ref]
    for p in refs:
        with Image.open(p) as im:
            im.verify()
    home = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    task = Path(tempfile.mkdtemp(prefix='codex-imagegen-', dir=out.parent))
    request = ('Generate exactly ONE image using the native image_gen tool. Read your current imagegen skill. '
               'Do not invoke codex-imagegen recursively. Do not modify shared skills. '
               'Use all attached references according to the request. Do not use another provider or API fallback. '
               'If image_gen is unavailable, report failure. Leave the native generated image in its normal '
               'Codex generated_images location; the caller collects it. Do not copy reference images as output. '
               'Do not generate extra previews or alternatives. Return a brief account of actual tool use.\n\n'
               + prompt)
    (task / 'request.md').write_text(request)
    cmd = [codex, 'exec', '--json', '--enable', 'image_generation', '--sandbox', 'workspace-write',
           '--skip-git-repo-check', '-C', str(task)]
    for ref in refs:
        cmd += ['--image', str(ref)]
    cmd += ['-']
    with (task / 'events.jsonl').open('w') as stdout, (task / 'stderr.log').open('w') as stderr:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
                                text=True, start_new_session=True)
        try:
            proc.communicate(request, timeout=args.timeout_sec)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
            raise ValueError(f'Codex interrupted or timed out; logs: {task}')
    if proc.returncode:
        raise ValueError(f'Codex exit {proc.returncode}; logs: {task}')
    tid = thread_id((task / 'events.jsonl').read_text())
    result = collect(home, tid, out)
    result.update(status='ok', thread_id=tid, task_dir=str(task), visual_review='pending')
    (task / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(json.dumps({'status': 'error', 'error': str(exc)}, ensure_ascii=False))
        sys.exit(1)
