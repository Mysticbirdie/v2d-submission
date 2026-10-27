import argparse
import copy
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import uuid
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from safetensors import safe_open


PATH_COLUMNS = ('object_urdf_paths', 'object_mesh_paths')
MOTION_COLUMNS = {'robot_root_position': (3,), 'robot_root_wxyz': (4,),
                  'robot_joint_positions': None, 'object_body_position': (1, 3),
                  'object_body_wxyz': (1, 4)}
ROBOT_DIR = 'robot_name=g1'
BUNDLE_LAYOUT_VERSION = 'whole_body_support_v1'
EMPTY_SUPPORT_REASON = 'empty_support_usda_with_ground_plane'
_SUPPORT_SHAPE = re.compile(r'^\s*(?:def|over)\s+(?:Cylinder|Cube)\b', re.MULTILINE)
_SUPPORT_COMPOSITION = re.compile(r'\b(?:subLayers|references|payload)\b')


def bundle_layout(sequence, robot_name='g1'):
    sequence_dir = f'whole_body/soma/sequence_id={sequence}'
    support = f'whole_body/reconstructed_stage/{sequence}_{robot_name}_support.usda'
    return dict(version=BUNDLE_LAYOUT_VERSION, robot_name=robot_name, sequence_dir=sequence_dir,
                parquet=f'{sequence_dir}/{ROBOT_DIR}/data.parquet', object_dir=f'{sequence_dir}/object',
                support=support)


def runtime_bundle_paths(bundle, manifest):
    bundle = Path(bundle).resolve()
    layout = manifest.get('layout')
    if not isinstance(layout, dict) or layout.get('version') != BUNDLE_LAYOUT_VERSION:
        raise ValueError('unsupported bundle layout')
    expected = bundle_layout(manifest['target_sequence'], layout.get('robot_name'))
    if layout != expected:
        raise ValueError('bundle layout does not match target sequence/robot contract')
    return {name: bundle / relative for name, relative in layout.items()
            if name in ('sequence_dir', 'parquet', 'object_dir', 'support')}


def resolve_support_usda_for_parquet(parquet_path, robot_name=None, human_motion_data_dir=None):
    path = Path(parquet_path).expanduser().resolve()
    parents = (path, *path.parents)
    sequence_dir = next((parent for parent in parents if parent.name.startswith('sequence_id=')), None)
    path_robot_name = next((parent.name.split('=', 1)[1] for parent in parents
                            if parent.name.startswith('robot_name=')), None)
    if sequence_dir is not None:
        sequence_id = sequence_dir.name.split('=', 1)[1]
        stage_dir = sequence_dir.parent.parent / 'reconstructed_stage'
        resolved_robot = robot_name or path_robot_name
        candidates = []
        if resolved_robot:
            candidates.append(stage_dir / f'{sequence_id}_{resolved_robot}_support.usda')
        candidates.append(stage_dir / f'{sequence_id}_support.usda')
        match = next((candidate for candidate in candidates if candidate.is_file()), None)
        if match is not None:
            return match
    if human_motion_data_dir is None or 'human_motion_data' not in path.parts:
        return None
    parts = path.parts
    dataset = parts[parts.index('human_motion_data') + 1]
    sequence_id = next((part[len('sequence_id='):] for part in parts
                        if part.startswith('sequence_id=')), None)
    if sequence_id is None:
        return None
    path = Path(human_motion_data_dir) / dataset / 'reconstructed_stage' / f'{sequence_id}_support.usda'
    return path if path.exists() else None


def inspect_support_usda(path):
    path = Path(path)
    if path.suffix != '.usda':
        raise ValueError(f'support surface must be a text USDA stage: {path}')
    if not path.is_file():
        raise FileNotFoundError(f'support surface does not exist: {path}')
    text = path.read_text()
    shape_count = len(_SUPPORT_SHAPE.findall(text))
    composition_arcs = bool(_SUPPORT_COMPOSITION.search(text))
    default = re.search(r'defaultPrim\s*=\s*"([^"]+)"', text)
    canonical_empty = (shape_count == 0 and not composition_arcs and
                       default is not None and default.group(1) == 'support_surfaces' and
                       re.search(r'^\s*def\s+Xform\s+"support_surfaces"', text, re.MULTILINE) is not None)
    return dict(path=str(path.resolve()), sha256=digest(path), collision_shape_count=shape_count,
                composition_arcs=composition_arcs, canonical_empty=canonical_empty)


def support_policy(saved, manifest):
    support = manifest['support']
    configured = bool(saved['scene'].get('support', False))
    ground = bool(saved['collision'].get('ground', False))
    scene_support = configured
    override = None
    if configured and support['collision_shape_count'] == 0:
        if not support['canonical_empty']:
            raise ValueError('support has no collision shapes and is not a canonical empty support_surfaces stage')
        if not ground:
            raise ValueError('empty support requires collision.ground=true')
        scene_support = False
        override = dict(reason=EMPTY_SUPPORT_REASON, field='scene.support', before=True, after=False,
                        support_sha256=support['sha256'])
    if not scene_support and not ground:
        raise ValueError('ground-free scenes require populated support geometry')
    return dict(configured_scene_support=configured, scene_support=scene_support,
                collision_ground=ground, override=override)


def mesh_bounds(path):
    vertices = []
    for line in Path(path).read_text().splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] == 'v':
            vertices.append([float(parts[1]), float(parts[2]), float(parts[3])])
    if not vertices:
        raise ValueError(f'object mesh has no vertices: {path}')
    values = np.asarray(vertices, dtype=float)
    return dict(path=str(path), sha256=digest(path), minimum=values.min(axis=0).tolist(),
                maximum=values.max(axis=0).tolist())


def _wxyz_to_xyzw(quat):
    quat = np.asarray(quat, dtype=float)
    return quat[..., [1, 2, 3, 0]]


def _rotate_xyzw(quat, points):
    quat = np.asarray(quat, dtype=float)
    points = np.asarray(points, dtype=float)
    u, w = quat[..., :3], quat[..., 3]
    return (2.0 * np.sum(u * points, axis=-1, keepdims=True) * u +
            (w * w - np.sum(u * u, axis=-1, keepdims=True)) * points +
            2.0 * w[..., None] * np.cross(u, points))


def _world_aabb(bounds, position, quat_xyzw, scale):
    minimum, maximum = np.asarray(bounds['minimum'], dtype=float), np.asarray(bounds['maximum'], dtype=float)
    corners = np.asarray([[x, y, z] for x in (minimum[0], maximum[0])
                          for y in (minimum[1], maximum[1])
                          for z in (minimum[2], maximum[2])])
    points = _rotate_xyzw(np.asarray(quat_xyzw, dtype=float), corners * float(scale)) + np.asarray(position, dtype=float)
    return points.min(axis=0), points.max(axis=0)


def _array(value):
    return np.asarray(value.numpy() if hasattr(value, 'numpy') else value)


def pre_rollout_scene_gate(setup, manifest, bundle):
    paths = runtime_bundle_paths(bundle, manifest)
    reference, scene = setup.reference, setup.scene
    if Path(setup.parquet_path).resolve() != paths['parquet']:
        raise ValueError('setup_scene consumed a different parquet path')
    if reference.metadata.sequence_id != manifest['target_sequence'] or reference.num_frames != manifest['frames']:
        raise ValueError('setup_scene reference identity/frame count mismatch')
    resolved = resolve_support_usda_for_parquet(setup.parquet_path,
                                                robot_name=manifest['layout']['robot_name'])
    if resolved is None or resolved.resolve() != paths['support']:
        raise ValueError('runtime support resolution did not select the manifest support file')
    support = inspect_support_usda(resolved)
    if support['sha256'] != manifest['support']['sha256']:
        raise ValueError('resolved support SHA does not match the bundle manifest')
    expected_enabled = manifest['support_policy']['scene_support']
    if expected_enabled and (setup.support_usda is None or Path(setup.support_usda).resolve() != paths['support']):
        raise ValueError('populated support was not passed into setup_scene')
    if not expected_enabled and setup.support_usda is not None:
        raise ValueError('empty-support override still passed a support stage into setup_scene')
    if bool(scene.collision_policy.ground) != manifest['support_policy']['collision_ground']:
        raise ValueError('scene ground-plane policy differs from the checkpoint/manifest contract')
    if expected_enabled != (scene.support is not None):
        raise ValueError('built scene support presence differs from the executed support policy')

    asset_refs = []
    for asset in reference.object_assets():
        asset_refs.append(asset.urdf_path)
    asset_refs.extend(reference.object_mesh_paths())
    asset_refs.extend(reference.object_urdf_paths())
    unresolved = sorted({path for path in asset_refs if not Path(path).is_file()})
    if unresolved:
        raise ValueError(f'unresolved object asset refs: {unresolved}')

    object_body_count = len(reference.object_body_names())
    bindings = list(scene.objects)
    if sum(len(binding.bodies) for binding in bindings) != object_body_count:
        raise ValueError('scene object body bindings do not cover the reference bodies')
    if any(len(binding.shapes) == 0 for binding in bindings):
        raise ValueError('scene object binding has no collision/visual shapes')
    if scene.model.body_count < object_body_count * scene.world_count:
        raise ValueError('scene model does not contain replicated object bodies')
    object_shape_count = sum(len(binding.shapes) for binding in bindings)
    expected_model_shapes = (scene.world_count * scene.collision_layout.shape_count +
                             int(scene.collision_policy.ground))
    if scene.model.shape_count != expected_model_shapes:
        raise ValueError('scene model shape count differs from replicated collision ownership/ground policy')

    joint_q = _array(scene.model.joint_q).reshape(scene.world_count, -1)
    expected_pos = np.asarray(reference.object_body_pos_w()[0], dtype=float)
    expected_quat = _wxyz_to_xyzw(np.asarray(reference.object_body_quat_w()[0], dtype=float))
    bounds = manifest['object_bounds']
    max_pose_error = max_aabb_error = 0.0
    for world in range(scene.world_count):
        for object_id, binding in enumerate(bindings):
            root = binding.root
            q_ids = root.free_q_ids
            actual_pos = joint_q[world, q_ids[0]:q_ids[0] + 3]
            actual_quat = joint_q[world, q_ids[3]:q_ids[3] + 4]
            offset = scene.object_root_position_offsets_w[world, object_id]
            expected_root_pos = expected_pos[root.reference_body_id] + offset
            expected_root_quat = expected_quat[root.reference_body_id]
            pose_error = float(np.max(np.abs(actual_pos - expected_root_pos)))
            quat_error = float(np.max(np.abs(actual_quat - expected_root_quat)))
            max_pose_error = max(max_pose_error, pose_error, quat_error)
            if pose_error > 1e-5 or quat_error > 1e-5:
                raise ValueError('frame-0 object world pose differs from donor parquet')
            scale = scene.object_scales[world, object_id]
            actual_min, actual_max = _world_aabb(bounds[root.reference_body_id], actual_pos, actual_quat, scale)
            expected_min, expected_max = _world_aabb(bounds[root.reference_body_id], expected_root_pos,
                                                     expected_root_quat, scale)
            aabb_error = float(np.max(np.abs(np.r_[actual_min, actual_max] - np.r_[expected_min, expected_max])))
            max_aabb_error = max(max_aabb_error, aabb_error)
            if aabb_error > 1e-5:
                raise ValueError('frame-0 object AABB differs from donor parquet/mesh')
    return dict(unresolved_asset_refs=unresolved, resolved_support=str(resolved),
                support_sha256=support['sha256'], scene_support=expected_enabled,
                object_bindings=len(bindings), object_body_count=object_body_count,
                object_shape_count=object_shape_count, model_body_count=int(scene.model.body_count),
                model_shape_count=int(scene.model.shape_count), worlds_checked=scene.world_count,
                frame0_pose_max_error=max_pose_error, frame0_aabb_max_error=max_aabb_error,
                aabb_check_scope='pose_consistency_only:not_model_geometry_validation',
                visual_check='not_available:no donor RGB/segmentation frame or camera contract in bundle')


def digest(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def json_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False,
                                    default=lambda data: {'bytes_hex': bytes(data).hex()}).encode()).hexdigest()


def motion_hash(row):
    return json_hash({key: value for key, value in row.items() if key not in PATH_COLUMNS})


def require_finite(value):
    if isinstance(value, float) and not np.isfinite(value):
        raise ValueError('nonfinite motion value')
    if isinstance(value, (list, tuple)):
        for item in value:
            require_finite(item)


def validate_assets(source):
    root = source / 'object'
    def dependency(parent, name):
        candidate = parent / name
        if Path(name).is_absolute() or not candidate.resolve().is_relative_to(root) or not candidate.is_file():
            raise ValueError(f'external or missing asset dependency: {name}')
    for path in root.iterdir():
        if path.suffix == '.urdf':
            tree = ET.parse(path)
            if len(tree.findall('.//link')) != 1 or tree.findall('.//joint'):
                raise ValueError('only a single rigid-link target URDF is supported')
            for mesh in tree.findall('.//mesh'):
                dependency(path.parent, mesh.attrib['filename'])
        elif path.suffix in ('.obj', '.mtl'):
            for line in path.read_text().splitlines():
                parts = line.split(maxsplit=1)
                if len(parts) == 2 and (parts[0] == 'mtllib' or parts[0].startswith('map_')):
                    dependency(path.parent, parts[1])


def runtime_hash(root):
    return json_hash({str(p.relative_to(root)): digest(p)
                      for p in sorted(Path(root).rglob('*.py')) if '__pycache__' not in p.parts})


def checkpoint_info(path):
    with safe_open(str(path), framework='numpy') as handle:
        metadata = handle.metadata()
    config = json.loads(metadata['user.resolved_config_json'])
    schema = json.loads(metadata['user.policy_schema_json'])
    if config['reference']['object_articulations'] != {'version': 1, 'entries': []}:
        raise ValueError('donor must have a single rigid-object articulation contract')
    if not config['task'].get('source_frame_playback'):
        raise ValueError('donor must use source-frame playback')
    return config, schema


def motion_row(path):
    table = pq.ParquetFile(path).read()
    if table.num_rows != 1:
        raise ValueError('expected one motion_v1 row')
    row = table.to_pylist()[0]
    for value in row.values():
        require_finite(value)
    if (row['schema_version'], row['motion_kind'], row['coord_frame']) != (
            'motion_v1', 'single_robot', 'robot_base_z_up'):
        raise ValueError('unsupported motion contract')
    frames = len(row['robot_root_position'])
    if frames < 2 or not np.isfinite(row['fps']) or row['fps'] <= 0:
        raise ValueError('invalid motion length/fps')
    for key, tail in MOTION_COLUMNS.items():
        values = np.asarray(row[key], dtype=float)
        expected = (frames, len(row['robot_joint_names'])) if tail is None else (frames, *tail)
        if values.shape != expected or not np.isfinite(values).all():
            raise ValueError(f'{key}: malformed or nonfinite motion')
    for key in ('robot_root_wxyz', 'object_body_wxyz'):
        if not np.allclose(np.linalg.norm(row[key], axis=-1), 1., atol=1e-3):
            raise ValueError(f'{key}: nonunit quaternion')
    if len(row['object_body_names']) != 1 or len(set(row['robot_joint_names'])) != len(row['robot_joint_names']):
        raise ValueError('expected one object and unique robot joints')
    return table, row, frames


def validate_reference(row, released, episode, kit, byo_reference=False):
    records = [json.loads(line) for line in (released / 'meta/episodes_metadata.jsonl').read_text().splitlines()]
    meta = next(item for item in records if item['episode_index'] == episode)
    sequence = meta['sequence_id']
    if Path(row['raw_motion_file']).parent.name != sequence or row['object_name'] != sequence + '_object':
        raise ValueError('target sequence identity mismatch')
    source = released / f'data/chunk-000/episode_{episode:06d}.parquet'
    data = pq.ParquetFile(source).read().to_pandas().sort_values('frame_index')
    if not np.array_equal(data.frame_index.to_numpy(), np.arange(len(row['robot_root_position']))):
        raise ValueError('target frame grid mismatch')
    positions = np.asarray(row['object_body_position'])[:, 0]
    quaternions = np.asarray(row['object_body_wxyz'])[:, 0]
    target = np.c_[positions, quaternions[:, [1, 2, 3, 0]]]
    released_pose = np.stack(data['observation.object.pose'])
    released_pose = released_pose[:, [0, 1, 2, 4, 5, 6, 3]]
    finite = np.isfinite(released_pose).all(axis=1)
    nonzero = np.linalg.norm(released_pose[:, 3:], axis=1) > 1e-8
    defect_frames = np.flatnonzero(~(finite & nonzero)).tolist()
    previous = list(sys.path)
    try:
        sys.path.insert(0, str(kit / 'tools'))
        with isolated_harness(kit / 'tools/pack_submission.py') as converter:
            keep = finite & nonzero
            _, position, angle, _ = converter.convert_track2_frame(
                target[keep], target[keep], released_pose[keep])
    except ValueError:
        if not byo_reference:
            raise
        # BYO Tier-3 conditioning is not a rigid transform of the released
        # Tier-2 stream by design; the submission path aligns the conditioned
        # reference against itself (--frame-references). Record the raw
        # deviation against released instead of the rigid residual.
        position = float(np.linalg.norm(target[keep, :3] - released_pose[keep, :3], axis=1).max())
        dot = np.abs(np.sum(target[keep, 3:] * released_pose[keep, 3:], axis=1))
        angle = float((2.0 * np.arccos(np.clip(dot, 0.0, 1.0))).max())
    finally:
        sys.path[:] = previous
    residual = {'position_m': position, 'angle_rad': angle}
    if defect_frames:
        residual['released_defect_frames'] = defect_frames
    return sequence, residual, source


def build_config(saved, manifest, bundle):
    if json_hash(saved) != manifest['original_config_sha256']:
        raise ValueError('original config hash mismatch')
    result = copy.deepcopy(saved)
    paths = runtime_bundle_paths(bundle, manifest)
    result['task']['parquet'] = str(paths['parquet'])
    result['reference']['parquet'] = str(paths['parquet'])
    result['reference']['num_frames'] = manifest['frames']
    policy = support_policy(saved, manifest)
    if policy['override'] != manifest.get('support_override'):
        raise ValueError('support override provenance does not match the bundle manifest')
    result['scene']['support'] = policy['scene_support']
    if result['task'].get('motion_start_frame', 0) != 0 or result['task'].get('motion_end_frame', -1) != -1:
        raise ValueError('donor must cover the complete source motion')
    restored = copy.deepcopy(result)
    allowed = [('task', 'parquet'), ('reference', 'parquet'), ('reference', 'num_frames')]
    if manifest.get('support_override') is not None:
        allowed.append(('scene', 'support'))
    for section, key in allowed:
        restored[section][key] = saved[section][key]
    if restored != saved:
        raise ValueError('configuration changed outside target input bookkeeping')
    return result


def prepare(source, donor_motion, checkpoint, released, episode, output, kit,
            self_task_control=False, byo_reference=False):
    source, donor_motion, checkpoint, released, output, kit = map(
        lambda p: Path(p).resolve(), (source, donor_motion, checkpoint, released, output, kit))
    if released.name != 'tier_2_synthetic_noise' or not (released / 'meta/episodes_metadata.jsonl').is_file():
        raise ValueError('released Tier-2 metadata required')
    if output.exists():
        raise FileExistsError(output)
    config, schema = checkpoint_info(checkpoint)
    table, row, frames = motion_row(source / ROBOT_DIR / 'data.parquet')
    _, donor, donor_frames = motion_row(donor_motion)
    donor_sequence = Path(donor['raw_motion_file']).parent.name
    if (config['task']['parquet'] != config['reference']['parquet'] or
            'sequence_id=' + donor_sequence not in Path(config['task']['parquet']).parts or
            donor['object_name'] != donor_sequence + '_object' or
            donor_frames != config['reference']['num_frames']):
        raise ValueError('donor motion/config identity mismatch')
    same_task = row['object_name'] == donor['object_name']
    if same_task and not self_task_control:
        raise ValueError('target must be distinct from donor unless explicitly preparing self-task control')
    if self_task_control and not same_task:
        raise ValueError('self-task control requires identical target and donor identity')
    if row['robot_joint_names'] != donor['robot_joint_names'] or row['fps'] != donor['fps']:
        raise ValueError('target robot joint order/fps differs from donor')
    sequence, residual, reference_path = validate_reference(
        row, released, episode, kit, byo_reference=byo_reference)
    files = sorted(path for path in source.rglob('*') if path.is_file())
    if any(path.is_symlink() or not path.resolve().is_relative_to(source) for path in files):
        raise ValueError('symlink/external asset in source bundle')
    validate_assets(source)
    support = source / ROBOT_DIR / f'{sequence}_g1_support.usda'
    if not support.is_file():
        raise ValueError('missing target support surface')
    support_info = inspect_support_usda(support)
    layout = bundle_layout(sequence)
    mode = 'self_task_control_diagnostic' if self_task_control else 'cross_episode_donor_diagnostic'
    manifest = dict(evaluation_mode=mode, diagnostic_only=True,
                    gpu_runtime_verified=False, submission_eligibility_verified=False,
                    target_episode=episode, target_sequence=sequence, tier='tier_2_synthetic_noise',
                    frames=frames, checkpoint_sha256=digest(checkpoint),
                    original_config_sha256=json_hash(config), policy_schema=schema,
                    source_motion_sha256=digest(source / ROBOT_DIR / 'data.parquet'),
                    donor_motion_sha256=digest(donor_motion),
                    released_input_sha256=digest(reference_path), rigid_residual=residual,
                    byo_reference=bool(byo_reference),
                    adapter_sha256=digest(__file__), source_root=str(source),
                    numerical_sha256=motion_hash(row), donor_sequence=donor_sequence,
                    converter_sha256=digest(kit / 'tools/pack_submission.py'),
                    layout=layout, bundle_mount_path=str(output),
                    support=dict(support_info, relpath=layout['support']))
    policy = support_policy(config, manifest)
    manifest['support_policy'] = {key: value for key, value in policy.items() if key != 'override'}
    manifest['support_override'] = policy['override']
    object_bounds = []
    for mesh_path in row['object_mesh_paths']:
        asset = source / 'object' / Path(mesh_path).name
        if not asset.is_file():
            raise ValueError(f'missing asset: {asset}')
        object_bounds.append(mesh_bounds(asset))
    manifest['object_bounds'] = object_bounds
    build_config(config, manifest, output)
    updated = copy.deepcopy(row)
    paths = runtime_bundle_paths(output, manifest)
    for key in PATH_COLUMNS:
        if len(row[key]) != 1:
            raise ValueError('expected one target asset path')
        asset = source / 'object' / Path(row[key][0]).name
        if not asset.is_file():
            raise ValueError(f'missing asset: {asset}')
        updated[key] = [str(paths['object_dir'] / asset.name)]
    output.mkdir(parents=True)
    for path in files:
        relative = path.relative_to(source)
        if path == source / ROBOT_DIR / 'data.parquet':
            continue
        if path == support:
            destination = paths['support']
        elif relative.parts[0] in ('object', ROBOT_DIR):
            destination = paths['sequence_dir'] / relative
        else:
            destination = paths['sequence_dir'] / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    motion = paths['parquet']
    motion.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist([updated], schema=table.schema), motion)
    _, written, _ = motion_row(motion)
    if any(written[k] != row[k] for k in row if k not in PATH_COLUMNS):
        raise ValueError('path relocation mutated motion data')
    manifest['files'] = {str(p.relative_to(output)): digest(p) for p in sorted(output.rglob('*')) if p.is_file()}
    manifest['manifest_sha256'] = json_hash(manifest)
    (output / 'transfer_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def verify_bundle(bundle, checkpoint):
    bundle = Path(bundle).resolve()
    manifest = json.loads((bundle / 'transfer_manifest.json').read_text())
    recorded = manifest.pop('manifest_sha256')
    if json_hash(manifest) != recorded or not manifest.get('diagnostic_only'):
        raise ValueError('manifest hash/diagnostic watermark mismatch')
    manifest['manifest_sha256'] = recorded
    mode = ('self_task_control_diagnostic' if manifest['target_sequence'] == manifest['donor_sequence']
            else 'cross_episode_donor_diagnostic')
    if manifest.get('evaluation_mode') != mode:
        raise ValueError('evaluation mode does not match donor/target identity')
    if digest(checkpoint) != manifest['checkpoint_sha256']:
        raise ValueError('checkpoint hash mismatch')
    # Adapter lineage: manifests pin the prepare-time adapter sha. Ancestor
    # adapters whose only diffs are prepare-side (verified: b6fc874d->b9b30091
    # touched only validate_reference) produce the identical bundle contract,
    # so their bundles remain valid under this runtime adapter.
    ADAPTER_LINEAGE_SHA256 = {
        '29e9a4d87c81c2d710d2f6984f0e125f96dd2584badfb582375d9931b785ef19',
        '366bf8bda4955669fa19a713cce06f88b6fad864a7c3589282acd3d826e3edbc',
    }
    if manifest['adapter_sha256'] not in (ADAPTER_LINEAGE_SHA256 | {digest(__file__)}):
        raise ValueError('adapter hash mismatch; prepare a fresh bundle')
    if manifest.get('bundle_mount_path') != str(bundle):
        raise ValueError('bundle moved: prepare at the exact runtime mount path')
    paths = runtime_bundle_paths(bundle, manifest)
    actual = {str(p.relative_to(bundle)) for p in bundle.rglob('*')
              if p.is_file() and p != bundle / 'transfer_manifest.json'}
    if actual != set(manifest['files']):
        raise ValueError('bundle file set mutated')
    for name, expected in manifest['files'].items():
        path = (bundle / name).resolve()
        if not path.is_relative_to(bundle) or digest(path) != expected:
            raise ValueError(f'asset/motion hash mismatch: {name}')
    _, row, _ = motion_row(paths['parquet'])
    if motion_hash(row) != manifest['numerical_sha256']:
        raise ValueError('numerical motion hash mismatch')
    for key in PATH_COLUMNS:
        if Path(row[key][0]).resolve().parent != paths['object_dir']:
            raise ValueError('bundle moved: prepare at the exact runtime mount path')
    resolved = resolve_support_usda_for_parquet(paths['parquet'], robot_name=manifest['layout']['robot_name'])
    if resolved is None or resolved.resolve() != paths['support']:
        raise ValueError('support resolution did not select the manifest reconstructed_stage file')
    support = inspect_support_usda(resolved)
    expected_support = manifest['support']
    if (support['sha256'] != expected_support['sha256'] or
            support['collision_shape_count'] != expected_support['collision_shape_count'] or
            support['canonical_empty'] != expected_support['canonical_empty'] or
            support['composition_arcs'] != expected_support['composition_arcs']):
        raise ValueError('resolved support does not match manifest support inspection')
    return manifest


def config_diff(before, after, prefix=''):
    if isinstance(before, dict) and isinstance(after, dict):
        result = {}
        for key in sorted(set(before) | set(after)):
            path = f'{prefix}.{key}' if prefix else str(key)
            if key not in before:
                result[path] = {'before': None, 'after': after[key]}
            elif key not in after:
                result[path] = {'before': before[key], 'after': None}
            else:
                result.update(config_diff(before[key], after[key], path))
        return result
    return {} if before == after else {prefix: {'before': before, 'after': after}}


def validate_runtime(bundle, checkpoint):
    bundle = Path(bundle).resolve()
    manifest = verify_bundle(bundle, checkpoint)
    saved, schema = checkpoint_info(checkpoint)
    executed = build_config(saved, manifest, bundle)
    paths = runtime_bundle_paths(bundle, manifest)
    resolved = resolve_support_usda_for_parquet(paths['parquet'], robot_name=manifest['layout']['robot_name'])
    if resolved is None or resolved.resolve() != paths['support']:
        raise ValueError('support resolver did not select the emitted reconstructed_stage file')
    support = inspect_support_usda(resolved)
    return dict(target_episode=manifest['target_episode'], target_sequence=manifest['target_sequence'],
                bundle_root=str(bundle), bundle_mount_path=manifest['bundle_mount_path'],
                parquet=str(paths['parquet']), object_dir=str(paths['object_dir']),
                resolved_support=str(resolved), support=support,
                support_policy=manifest['support_policy'], support_override=manifest['support_override'],
                executed_scene_support=executed['scene']['support'],
                collision_ground=executed['collision']['ground'], config_diff=config_diff(saved, executed),
                checkpoint_sha256=manifest['checkpoint_sha256'], adapter_sha256=manifest['adapter_sha256'],
                policy_schema=schema)


@contextmanager
def isolated_harness(path):
    name = '_v2d_donor_harness_' + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.modules.pop(name, None)


def evaluate(bundle, checkpoint, harness_path, output, worlds, expected_runtime_sha256, diagnostics=False,
             gate_cfg=None):
    bundle, checkpoint, harness_path, output = map(Path, (bundle, checkpoint, harness_path, output))
    bundle = bundle.resolve()
    manifest = verify_bundle(bundle, checkpoint)
    saved, schema = checkpoint_info(checkpoint)
    build_config(saved, manifest, bundle)
    code_root = harness_path.resolve().parents[2]
    runtime_digest, harness_digest = runtime_hash(code_root), digest(harness_path)
    if not expected_runtime_sha256 or runtime_digest != expected_runtime_sha256:
        raise ValueError('runtime source hash mismatch')
    if worlds < 1 or output.exists():
        raise ValueError('positive world count and a fresh output directory required')
    import flash_chord
    if Path(flash_chord.__file__).resolve().parent != harness_path.resolve().parents[1]:
        raise ValueError('imported runtime package differs from pinned harness tree')
    from flash_chord.training.checkpoint_metadata import policy_schema, validate_policy_schema
    output.mkdir(parents=True)
    executed = {}
    schema_checked = []
    pre_rollout = {}
    diagnostic_receipt = None
    diagnostic_path = Path(__file__).with_name('track2_diagnostics.py')
    diagnostic_hash = digest(diagnostic_path) if diagnostics else None
    gate_receipt = None
    gate_path = Path(__file__).with_name('t2_truth_gate_eval.py')
    gate_hash = digest(gate_path) if gate_cfg else None
    gate_cfg_hash = digest(Path(gate_cfg)) if gate_cfg else None
    with isolated_harness(harness_path) as harness:
        if diagnostics:
            with isolated_harness(diagnostic_path) as diagnostic_module:
                diagnostic_receipt = diagnostic_module.attach(
                    harness, output / 'diagnostics', worlds, build_config(saved, manifest, bundle))
        if gate_cfg:
            with isolated_harness(gate_path) as gate_module:
                gate_receipt = gate_module.attach_gate(harness, worlds, str(gate_cfg))
        original_config, original_env = harness.checkpoint_config, harness.RLEnv
        original_setup = harness.setup_scene
        def target_config(metadata):
            return build_config(original_config(metadata), manifest, bundle)
        def checked_setup(*args, **kwargs):
            setup = original_setup(*args, **kwargs)
            pre_rollout.update(pre_rollout_scene_gate(setup, manifest, bundle))
            return setup
        original_omega = harness.OmegaConf
        class CapturedConfig(original_omega):
            @staticmethod
            def create(config):
                result = original_omega.create(config)
                executed.update(original_omega.to_container(result, resolve=True))
                return result
        def checked_env(*args, **kwargs):
            env = original_env(*args, **kwargs)
            validate_policy_schema(schema, policy_schema(env.action, env.observation_strategy))
            schema_checked.append(True)
            return env
        harness.checkpoint_config, harness.RLEnv = target_config, checked_env
        harness.setup_scene, harness.OmegaConf = checked_setup, CapturedConfig
        trajectory = output / f"episode_{manifest['target_episode']:06d}.parquet"
        result = harness.evaluate_checkpoint(checkpoint, world_count=worlds, reset_mode='explicit',
                                            object_trajectories_output=trajectory, eval_script=Path(__file__))
        harness.write_evaluation_report(output / 'evaluation.json', result)
    verify_bundle(bundle, checkpoint)
    if diagnostics and (not diagnostic_receipt or digest(diagnostic_path) != diagnostic_hash):
        raise ValueError('diagnostic helper drift or missing sidecar')
    if gate_cfg and (not gate_receipt or digest(gate_path) != gate_hash or
                     digest(Path(gate_cfg)) != gate_cfg_hash):
        raise ValueError('gate helper drift or missing gate receipt')
    if (runtime_hash(code_root) != runtime_digest or digest(harness_path) != harness_digest or
            not executed or not schema_checked or not pre_rollout):
        raise ValueError('runtime drift or missing config/schema/scene-gate verification')
    table = pq.ParquetFile(trajectory).read()
    metadata = dict(table.schema.metadata or {})
    if (metadata.get(b'flash_chord.checkpoint_sha256', b'').decode() != manifest['checkpoint_sha256'] or
            metadata.get(b'flash_chord.reference_parquet', b'').decode() != executed['task']['parquet'] or
            int(metadata.get(b'flash_chord.step_count', b'0')) != manifest['frames'] or
            int(metadata.get(b'flash_chord.world_count', b'0')) != worlds or
            table.num_rows != manifest['frames'] * worlds):
        raise ValueError('export provenance or complete frame/world grid mismatch')
    for key in ('evaluation_mode', 'target_episode', 'target_sequence', 'manifest_sha256', 'checkpoint_sha256'):
        metadata[('v2d.transfer.' + key).encode()] = str(manifest[key]).encode()
    if gate_cfg:
        metadata[b'v2d.transfer.gate_sha256'] = gate_hash.encode()
        metadata[b'v2d.transfer.gate_cfg_sha256'] = gate_cfg_hash.encode()
    pq.write_table(table.replace_schema_metadata(metadata), trajectory)
    (output / 'transfer_receipt.json').write_text(json.dumps(dict(
        manifest=manifest, executed_config=executed, executed_config_sha256=json_hash(executed),
        support_override=manifest['support_override'], support_policy=manifest['support_policy'],
        pre_rollout_gate=pre_rollout, bundle_mount_path=manifest['bundle_mount_path'],
        runtime_source_sha256=runtime_digest, harness_sha256=harness_digest,
        output_sha256=digest(trajectory), checkpoint_after_sha256=digest(checkpoint),
        diagnostics=diagnostic_receipt, diagnostic_helper_sha256=diagnostic_hash,
        gate_receipt=gate_receipt, gate_helper_sha256=gate_hash, gate_cfg_sha256=gate_cfg_hash,
        evaluation_completed=True, policy_schema_verified=True), indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    prep = sub.add_parser('prepare')
    for name in ('source', 'donor-motion', 'checkpoint', 'released', 'output', 'kit'):
        prep.add_argument('--' + name, type=Path, required=True)
    prep.add_argument('--episode', type=int, required=True)
    prep.add_argument('--self-task-control', action='store_true')
    prep.add_argument('--byo-reference', action='store_true')
    run = sub.add_parser('evaluate')
    for name in ('bundle', 'checkpoint', 'harness', 'output'):
        run.add_argument('--' + name, type=Path, required=True)
    run.add_argument('--worlds', type=int, default=4096)
    run.add_argument('--runtime-sha256', required=True)
    run.add_argument('--diagnostics', action='store_true')
    run.add_argument('--gate-cfg', type=Path)
    validate = sub.add_parser('validate-runtime')
    for name in ('bundle', 'checkpoint'):
        validate.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        result = prepare(args.source, args.donor_motion, args.checkpoint, args.released,
                         args.episode, args.output, args.kit, self_task_control=args.self_task_control,
                         byo_reference=args.byo_reference)
        print(json.dumps(result, indent=2))
    elif args.command == 'evaluate':
        evaluate(args.bundle, args.checkpoint, args.harness, args.output, args.worlds, args.runtime_sha256,
                 diagnostics=args.diagnostics, gate_cfg=args.gate_cfg)
    elif args.command == 'validate-runtime':
        print(json.dumps(validate_runtime(args.bundle, args.checkpoint), indent=2))


if __name__ == '__main__':
    main()
