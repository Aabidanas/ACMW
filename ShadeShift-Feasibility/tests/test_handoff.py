"""Synthetic archive bytes test transport integrity, never geographic accuracy."""
import json
from pathlib import Path
import stat
import zipfile
import pytest
from scripts.handoff_data import REQUIRED, MANIFEST, HandoffError, pack, verify, install, dataset_id


@pytest.fixture
def source(tmp_path):
    source = tmp_path / 'source'; source.mkdir()
    for name in REQUIRED:
        (source / name).write_bytes(('SYNTHETIC TRANSPORT FIXTURE ' + name).encode())
    (source / 'dataset.json').write_text(json.dumps(dict(version='synthetic-only')))
    (source / 'structure_review.json').write_text(json.dumps(dict(targets=[], verified_overrides=[])))
    return source


def rewrite(src, dest, change=None, extra=None):
    with zipfile.ZipFile(src) as original, zipfile.ZipFile(dest, 'w') as modified:
        for name in original.namelist():
            data = original.read(name)
            if change and name == change:
                data += b'changed'
            modified.writestr(name, data)
        if extra:
            modified.writestr(*extra)


def test_round_trip_preserves_every_source_byte_and_refuses_overwrite(source, tmp_path):
    archive = tmp_path / 'data.zip'
    report = pack(source, archive)
    assert report['dataset_id'] == dataset_id(source)
    assert verify(archive)['dataset_id'] == report['dataset_id']
    target = tmp_path / 'installed'
    install(archive, target)
    for name in REQUIRED + ('structure_review.json',):
        assert (source / name).read_bytes() == (target / name).read_bytes()
    assert 'CC BY-NC' in (target / 'NOTICES.txt').read_text()
    with pytest.raises(HandoffError, match='already exists'):
        install(archive, target)
    assert (source / 'buildings.gpkg').exists()


def test_pack_reports_missing_assets_and_never_overwrites_archive(source, tmp_path):
    output = tmp_path / 'data.zip'; pack(source, output)
    with pytest.raises(HandoffError, match='already exists'):
        pack(source, output)
    (source / 'water.geojson').unlink()
    with pytest.raises(HandoffError, match='water.geojson'):
        pack(source, tmp_path / 'another.zip')


def test_mutated_member_is_detected_even_without_sidecar(source, tmp_path):
    original = tmp_path / 'original.zip'; pack(source, original)
    changed = tmp_path / 'changed.zip'
    rewrite(original, changed, change='district/buildings.gpkg')
    with pytest.raises(HandoffError, match='size|checksum'):
        verify(changed)


@pytest.mark.parametrize('name', ['../escape.txt', '/absolute.txt', 'district/../../escape.txt', 'district/extra.key'])
def test_unlisted_or_traversal_members_are_rejected_before_install(source, tmp_path, name):
    original = tmp_path / 'original.zip'; pack(source, original)
    changed = tmp_path / 'changed.zip'; rewrite(original, changed, extra=(name, b'bad'))
    target = tmp_path / 'new-target'
    with pytest.raises(HandoffError, match='Manifest'):
        install(changed, target)
    assert not target.exists()


def test_sidecar_catches_archive_corruption(source, tmp_path):
    output = tmp_path / 'data.zip'; pack(source, output)
    with output.open('ab') as f:
        f.write(b'damaged transport')
    with pytest.raises(HandoffError, match='Archive checksum'):
        verify(output)


def test_cache_selection_uses_current_dataset_and_only_demo_window(source, tmp_path):
    cache = source / 'shadow_cache' / dataset_id(source); cache.mkdir(parents=True)
    for when in ['120230', '180230']:
        (cache / f'20261130T{when}_central_300_shade.wkb').write_bytes(b'synthetic')
    output = tmp_path / 'data.zip'; report = pack(source, output)
    assert report['cache_files'] == 1
    manifest = verify(output)
    assert any('120230' in x['path'] for x in manifest['files'])
    assert not any('180230' in x['path'] for x in manifest['files'])
