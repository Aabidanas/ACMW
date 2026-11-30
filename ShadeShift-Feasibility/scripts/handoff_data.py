"""Pack, integrity-check and install local district assets; never publish or download."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ('dataset.json', 'boundary.geojson', 'buildings.gpkg', 'walking_inside.graphml',
            'walking_mapped_paths.graphml', 'water.geojson', 'pois.geojson')
OPTIONAL = ('structure_review.json',)
MANIFEST = 'BUNDLE_MANIFEST.json'
MAX_BYTES = 256 * 1024 * 1024
CACHE = re.compile(r'district/shadow_cache/[0-9a-f]{24}/20261130T\d{6}_central_300_(shade|unknown)\.wkb')
NOTICES = """ShadeShift Business Bay — local team data handoff

© OpenStreetMap contributors. OSM data/footprints: ODbL 1.0.
https://www.openstreetmap.org/copyright

GlobalBuildingAtlas: Zhu, Chen, Zhang, Shi and Wang (2025), ESSD 17,
6647–6668, doi:10.5194/essd-17-6647-2025.
GBA.ODbLPolygon: ODbL. GBA.LoD1 estimated heights: CC BY-NC 4.0.
https://github.com/zhu-xlab/GlobalBuildingAtlas
https://huggingface.co/datasets/zhu-xlab/GBA.LoD1
https://huggingface.co/datasets/zhu-xlab/GBA.ODbLPolygon

Original data attributes, unknowns and provenance are retained byte-for-byte.
This archive does not grant new rights or resolve mixed-database licensing.
Prepared locally for the existing educational team workflow; not uploaded or
sent by this tool. Keep out of the public source repository. Preserve this
notice and review docs/DATA_SOURCES.md before any further distribution or reuse.

Predictions are not field-verified navigation or medical safety guidance.
Shadow buffer: 2.2 km; supported daylight solar elevation >=25 degrees.
Deck/sidewalk/access uncertainties and unknown heights remain unchanged.
"""


class HandoffError(ValueError):
    pass


def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        h.update(chunk)
    return h.hexdigest()


def file_hash(path):
    with Path(path).open('rb') as stream:
        return digest(stream)


def dataset_id(directory):
    h = hashlib.sha256(b'ShadeShift-shadow-v1-ground-parts-unknown-envelope')
    for name in ['buildings.gpkg', 'boundary.geojson', 'dataset.json']:
        with (directory / name).open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                h.update(chunk)
    return h.hexdigest()[:24]


def check_files(directory):
    missing = [name for name in REQUIRED if not (directory / name).is_file()]
    if missing:
        raise HandoffError('Missing prepared assets: ' + ', '.join(missing) +
                           '. Install the team data ZIP; a GitHub clone alone does not include data.')


def pack(directory, output, include_demo_cache=True):
    directory, output = Path(directory).resolve(), Path(output).resolve()
    check_files(directory)
    if output.exists() or Path(str(output) + '.sha256').exists():
        raise HandoffError('Output already exists; choose a new archive name')
    identifier = dataset_id(directory)
    sources = {f'district/{name}': directory / name for name in REQUIRED + OPTIONAL if (directory / name).is_file()}
    if include_demo_cache:
        # Reuse actual cached noon geometry, not hardcoded route answers. Other dates compute normally.
        for p in sorted((directory / 'shadow_cache' / identifier).glob('20261130T*_central_300_*.wkb')):
            if '114500' <= p.name[9:15] <= '123000':
                sources[f'district/shadow_cache/{identifier}/{p.name}'] = p
    notices = NOTICES.encode('utf-8')
    entries = [dict(path=name, bytes=p.stat().st_size, sha256=file_hash(p)) for name, p in sources.items()]
    entries.append(dict(path='NOTICES.txt', bytes=len(notices), sha256=hashlib.sha256(notices).hexdigest()))
    manifest = dict(format='shadeshift-district-handoff', version=1,
                    created_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    dataset_id=identifier, dataset_version=json.loads((directory / 'dataset.json').read_text(encoding='utf-8')).get('version'),
                    required_files=list(REQUIRED), cache_policy='Existing 2026-11-30 central noon states only; optional acceleration',
                    redistribution='Local preparation only; original source licences apply; not unrestricted public redistribution', files=entries)
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix='.handoff-', suffix='.zip', dir=output.parent)
    os.close(fd)
    temp = Path(temp_name)
    try:
        with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name, p in sources.items():
                archive.write(p, name)
            archive.writestr('NOTICES.txt', notices)
            archive.writestr(MANIFEST, json.dumps(manifest, indent=2))
        verify(temp)
        temp.rename(output)
    finally:
        if temp.exists():
            temp.unlink()
    checksum = file_hash(output)
    Path(str(output) + '.sha256').write_text(f'{checksum}  {output.name}\n', encoding='ascii')
    return dict(archive=str(output), archive_bytes=output.stat().st_size, sha256=checksum,
                dataset_id=identifier, file_count=len(entries), cache_files=sum('/shadow_cache/' in x for x in sources))


def verify(path):
    path = Path(path)
    sidecar = Path(str(path) + '.sha256')
    if sidecar.exists():
        parts = sidecar.read_text(encoding='ascii').split()
        if not parts or not re.fullmatch('[0-9a-f]{64}', parts[0]) or parts[0] != file_hash(path):
            raise HandoffError('Archive checksum mismatch; obtain an intact copy')
    try:
        with zipfile.ZipFile(path) as archive:
            infos = archive.infolist()
            names = [i.filename for i in infos]
            if len(names) != len(set(names)) or MANIFEST not in names:
                raise HandoffError('Archive has duplicate members or no manifest')
            if sum(i.file_size for i in infos) > MAX_BYTES or archive.getinfo(MANIFEST).file_size > 1024 * 1024:
                raise HandoffError('Archive exceeds the handoff size limit')
            manifest = json.loads(archive.read(MANIFEST))
            if manifest.get('format') != 'shadeshift-district-handoff' or manifest.get('version') != 1:
                raise HandoffError('Unsupported handoff format')
            records = manifest['files']
            listed = [r['path'] for r in records]
            required = {f'district/{name}' for name in REQUIRED} | {'NOTICES.txt'}
            if len(listed) != len(set(listed)) or set(names) != set(listed) | {MANIFEST} or not required <= set(listed):
                raise HandoffError('Manifest does not match the complete required file set')
            allowed = required | {f'district/{name}' for name in OPTIONAL}
            for record in records:
                name = record['path']
                if name not in allowed and not CACHE.fullmatch(name):
                    raise HandoffError('Unexpected archive member: ' + str(name))
                info = archive.getinfo(name)
                if stat.S_ISLNK(info.external_attr >> 16) or info.file_size != record['bytes']:
                    raise HandoffError('Invalid member type or size: ' + name)
                with archive.open(name) as stream:
                    if digest(stream) != record['sha256']:
                        raise HandoffError('File checksum mismatch: ' + name)
            return manifest
    except (zipfile.BadZipFile, KeyError, TypeError, json.JSONDecodeError, UnicodeError, IndexError) as e:
        raise HandoffError('Invalid or damaged handoff archive') from e


def install(path, target):
    manifest = verify(path)
    target = Path(target).resolve()
    if target.exists():
        raise HandoffError('Target already exists; existing data will not be overwritten. Choose a fresh --data-dir.')
    target.parent.mkdir(parents=True, exist_ok=True)
    # All archive paths are allowlisted first; stage under the explicit target parent.
    with tempfile.TemporaryDirectory(prefix='.district-handoff-', dir=target.parent) as temp:
        staging = Path(temp).resolve()
        if not staging.is_relative_to(target.parent):
            raise HandoffError('Staging directory is outside the selected target parent')
        with zipfile.ZipFile(path) as archive:
            for record in manifest['files']:
                name = record['path']
                relative = PurePosixPath(name).relative_to('district') if name.startswith('district/') else PurePosixPath(name)
                destination = staging.joinpath(*relative.parts)
                if not destination.resolve().is_relative_to(staging):
                    raise HandoffError('Unsafe archive path')
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(name) as source, destination.open('xb') as sink:
                    for chunk in iter(lambda: source.read(1024 * 1024), b''):
                        sink.write(chunk)
        (staging / MANIFEST).write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        if dataset_id(staging) != manifest['dataset_id']:
            raise HandoffError('Dataset identity does not match the manifest')
        # Rename on the same filesystem; the source data package remains untouched.
        staging.rename(target)
    return dict(installed_to=str(target), dataset_id=manifest['dataset_id'], verified_files=len(manifest['files']))


def smoke(directory):
    check_files(directory)
    sys.path.insert(0, str(ROOT))
    from fastapi.testclient import TestClient
    from backend.app import create_app
    with TestClient(create_app(data_dir=directory)) as client:
        health = client.get('/health'); assert health.status_code == 200
        coverage = client.get('/api/coverage'); assert coverage.status_code == 200
        context = client.get('/api/map-context'); assert context.status_code == 200
        buildings = client.get('/api/buildings'); assert buildings.status_code == 200
        shadows = client.get('/api/shadows', params={'timestamp': '2026-11-30T12:00:00+04:00'})
        assert shadows.status_code == 200
        result = client.post('/api/routes/compare', json=dict(origin=[55.2614374, 25.1910917],
            destination=[55.2668184, 25.1927499], departure='2026-11-30T12:00:00+04:00', max_detour_seconds=120))
        assert result.status_code == 200
        route = result.json()['result']
        for candidate in route['candidates']:
            assert candidate['walking_time_s'] <= route['baseline']['walking_time_s'] + 120 + 1e-6
        return dict(status='passed', dataset_id=health.json()['dataset_id'],
                    building_features=len(buildings.json()['result']['features']),
                    route_status=route['status'], minimum_conditional_sun_reduction_s=route['minimum_conditional_sun_reduction_s'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('pack'); p.add_argument('--data-dir', type=Path, default=ROOT / 'data/processed/district')
    p.add_argument('--output', type=Path, default=ROOT / 'handoff/business-bay-2026-11-30.zip'); p.add_argument('--no-demo-cache', action='store_true')
    p = commands.add_parser('verify'); p.add_argument('archive', type=Path)
    p = commands.add_parser('install'); p.add_argument('archive', type=Path); p.add_argument('--data-dir', type=Path, default=ROOT / 'data/processed/district')
    p = commands.add_parser('check'); p.add_argument('--data-dir', type=Path, default=ROOT / 'data/processed/district')
    args = parser.parse_args()
    try:
        if args.command == 'pack': result = pack(args.data_dir, args.output, not args.no_demo_cache)
        elif args.command == 'verify':
            m = verify(args.archive); result = dict(status='verified', dataset_id=m['dataset_id'], file_count=len(m['files']))
        elif args.command == 'install': result = install(args.archive, args.data_dir)
        else: result = smoke(args.data_dir)
        print(json.dumps(result, indent=2))
    except (HandoffError, OSError, AssertionError) as e:
        print(json.dumps(dict(status='handoff_failed', reason=str(e))))
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
