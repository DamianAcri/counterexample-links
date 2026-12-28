"""Audit the archived experiments in a throwaway copy. Use --full for a fresh scan."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / 'experiments'
PY = sys.executable
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1',
           MKL_NUM_THREADS='1', PYTHONUTF8='1')
ENV.pop('PYTHONOPTIMIZE', None)


def run(directory, *args, output=None):
    caption = ' '.join('python' if a == PY else Path(a).name if isinstance(a, Path)
                       else a for a in args)
    print(f'[{directory.name}] {caption}' + (f' > {output}' if output else ''), flush=True)
    if output:
        with (directory / output).open('wb') as out:
            subprocess.run(args, cwd=directory, env=ENV, check=True, stdout=out)
    else:
        subprocess.run(args, cwd=directory, env=ENV, check=True)


def check(original, fresh):
    if not fresh.is_file():
        raise SystemExit(f'Missing regenerated output: {fresh.name}')
    if original.read_bytes() != fresh.read_bytes():
        # Allow platform-dependent line endings for text snapshots.
        if original.read_text(encoding='utf-8') != fresh.read_text(encoding='utf-8'):
            raise SystemExit(f'Output changed: {original.relative_to(ROOT)}. '
                             'Inspect the difference before updating any reference data. '
                             'NumPy versions may affect spectral interval endpoints.')
        print(f'Line endings differ in {fresh.name}, text matches.')


def replay(work, full):
    tree = work / 'experiments'
    shutil.copytree(EXP, tree, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    v1, v2, v3 = [tree / x for x in ('MathDB_pilot', 'MathDB_verificacion', 'MathDB_prueba')]
    run(v1, PY, '-m', 'unittest', '-v')
    for src, out in [('pilot.py', 'results.json'), ('pairs.py', 'pairs.json'), ('trees.py', 'trees.csv')]:
        run(v1, PY, src, output=out)
    run(v1, PY, 'crosscheck.py')
    (v1 / 'MathDB_pairs.html').unlink()
    run(tree, PY, 'build_demo.py')
    if full:
        for directory in (v2, v3):
            for file in directory.glob('*.csv'):
                file.unlink()
        (v3 / 'targets.txt').unlink()
        direct = work / 'direct'
        run(v2, ENV.get('CXX', 'g++'), '-O3', '-std=c++17', 'direct.cpp', '-o', direct)
        run(v2, direct, output='direct.csv')
    run(v2, PY, 'check.py')
    run(v2, PY, 'pairs.py')
    (v3 / 'MathDB_comparacion.html').unlink()
    if full:
        # The archived shell script calls python3. Use the same interpreter as here.
        entry = work / 'python3'
        entry.write_text('#!/bin/sh\nexec "$PILOT_PYTHON" "$@"\n', encoding='utf-8')
        entry.chmod(0o700)
        ENV['PILOT_PYTHON'] = PY
        ENV['PATH'] = str(work) + os.pathsep + ENV['PATH']
        run(v3, 'sh', 'run.sh')
    else:
        for args in [('small.py',), ('control.py',), ('verify.py',),
                     ('audit.py', 'prepare'), ('audit.py',), ('build.py',)]:
            run(v3, PY, *args)
    files = [p for p in EXP.rglob('*') if p.suffix in {'.csv', '.json', '.txt'}
             or p.name in {'MathDB_pairs.html', 'MathDB_comparacion.html'}]
    for original in sorted(files):
        check(original, tree / original.relative_to(EXP))
    print(f'All {len(files)} archived output files match. '
          + ('Full replay completed.' if full else 'Used saved C++ and spectral outputs.'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='rebuild every sweep with C++17 and NumPy on POSIX')
    args = parser.parse_args()
    if args.full and os.name != 'posix':
        parser.error('Use Linux, macOS or WSL for --full.')
    run(ROOT, PY, 'tools/check_case.py')
    run(ROOT, PY, 'tools/check_case.py', '--proof-only')
    run(ROOT, PY, 'tools/build_explorer.py', '--check')
    run(ROOT, PY, '-m', 'unittest', 'discover', '-s', 'tests', '-v')
    with tempfile.TemporaryDirectory(prefix='tree-replay-') as name:
        replay(Path(name), args.full)


if __name__ == '__main__':
    main()
