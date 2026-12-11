"""Recover and verify the exact presentation and report artifacts. Standard library only."""
from pathlib import Path
import argparse, hashlib, json, os, tempfile


def git_sha(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release-dir', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, default=None)
    args = parser.parse_args()
    root = args.release_dir.resolve()
    dest = (args.output or root / 'assembled').resolve()
    dest.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    for item in manifest['artifacts']:
        if item.get('parts'):
            pieces = []
            for part in item['parts']:
                data = (root / part['path']).read_bytes()
                if len(data) != part['bytes'] or git_sha(data) != part['git_blob_sha1']:
                    raise ValueError(f"Invalid part: {part['path']}")
                pieces.append(data)
            data = b''.join(pieces)
        else:
            data = (root / item['path']).read_bytes()
        if (len(data) != item['bytes'] or git_sha(data) != item['git_blob_sha1']
                or hashlib.sha256(data).hexdigest() != item['sha256']):
            raise ValueError(f"Invalid complete artifact: {item['filename']}")
        target = dest / item['filename']
        if target.exists() and target.read_bytes() != data:
            raise FileExistsError(f'Refusing to overwrite different file: {target}')
        if not target.exists():
            with tempfile.NamedTemporaryFile(dir=dest, delete=False) as handle:
                handle.write(data)
                tmp = Path(handle.name)
            try:
                os.replace(tmp, target)
            finally:
                tmp.unlink(missing_ok=True)
        print(f"Verified {target.name}: {item['bytes']} bytes, SHA-256 {item['sha256']}")


if __name__ == '__main__':
    main()
