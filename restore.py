"""Restore only manifest-listed data from a local production bundle, never code."""
import hashlib
from pathlib import Path
import shutil
import sys
from uuid import uuid4
import zipfile

ROOT = Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def restore(archive):
    entries = (ROOT / 'ASSETS.sha256').read_text('utf8').splitlines()
    restored = 0
    with zipfile.ZipFile(archive) as z:
        for line in entries:
            expected, name = line.split('  ', 1)
            target = ROOT / name
            if not target.resolve().is_relative_to(ROOT) or target.is_symlink():
                raise ValueError(name)
            if target.exists():
                if digest(target) != expected:
                    raise RuntimeError(f'Local changes in {name}. Back them up before restoring.')
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            # A sibling file inherits the target folder's access rules on Windows.
            stage = target.with_name('.asset-' + uuid4().hex)
            try:
                with z.open(name) as src, stage.open('xb') as dest:
                    shutil.copyfileobj(src, dest)
                if digest(stage) != expected:
                    raise ValueError(f'Checksum failed for {name}')
                stage.rename(target)
            finally:
                stage.unlink(missing_ok=True)
            restored += 1
    print(f'{len(entries)} assets verified, {restored} restored.')

if __name__ == '__main__':
    restore(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / 'Production_Source.zip')
