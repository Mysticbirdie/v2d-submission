# utils3d/numpy compat graft — vendored from utils3d@3913c65 (Mar 2025).
#
# Why this exists: the vast Track-1 env is unified, but upstream ships
# separate docker images per module and their pins collide on `utils3d`:
#   - sam-3d_objects (via MoGe@a8c37341) expects utils3d@3913c65-era names:
#       depth_edge, normals_edge, points_to_normals, image_uv, image_mesh
#   - moge@925b8ed (both model/v1.py and model/v2.py) calls utils3d.pt.*,
#       an alias that only exists at utils3d@3fab839f (Oct 2025)
# At 3fab839f the numpy functions were renamed to *_map forms. We keep
# utils3d@3fab839f (needed for the pt alias + current API) and graft the
# 3913c65 implementations here under their original names.
#
# Install: copy this file to <site-packages>/utils3d/numpy/_v2d_compat.py
# and append its names to utils3d/numpy/__init__.py (see bootstrap).
import functools
import warnings
from numbers import Number
from typing import Tuple, Union

import numpy as np

try:
    from ..helpers import no_warnings  # utils3d@3fab839f
except ImportError:  # pragma: no cover - other utils3d layouts
    try:
        from .._helpers import no_warnings  # utils3d@3913c65
    except ImportError:
        def no_warnings(category=Warning):
            def deco(fn):
                @functools.wraps(fn)
                def wrapper(*a, **kw):
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", category)
                        return fn(*a, **kw)
                return wrapper
            return deco


# --- helpers (vendored from 3913c65 utils.py) --------------------------------

def sliding_window_1d(x: np.ndarray, window_size: int, stride: int, axis: int = -1):
    assert x.shape[axis] >= window_size, (
        f"kernel_size ({window_size}) is larger than axis_size ({x.shape[axis]})")
    axis = axis % x.ndim
    shape = (*x.shape[:axis], (x.shape[axis] - window_size + 1) // stride,
             *x.shape[axis + 1:], window_size)
    strides = (*x.strides[:axis], stride * x.strides[axis],
               *x.strides[axis + 1:], x.strides[axis])
    return np.lib.stride_tricks.as_strided(x, shape=shape, strides=strides)


def sliding_window_nd(x: np.ndarray, window_size: Tuple[int, ...],
                      stride: Tuple[int, ...], axis: Tuple[int, ...]) -> np.ndarray:
    axis = [axis[i] % x.ndim for i in range(len(axis))]
    for i in range(len(axis)):
        x = sliding_window_1d(x, window_size[i], stride[i], axis[i])
    return x


def sliding_window_2d(x: np.ndarray, window_size, stride,
                      axis: Tuple[int, int] = (-2, -1)) -> np.ndarray:
    if isinstance(window_size, int):
        window_size = (window_size, window_size)
    if isinstance(stride, int):
        stride = (stride, stride)
    return sliding_window_nd(x, window_size, stride, axis)


def max_pool_1d(x: np.ndarray, kernel_size: int, stride: int,
                padding: int = 0, axis: int = -1):
    axis = axis % x.ndim
    if padding > 0:
        fill_value = np.nan if x.dtype.kind == 'f' else np.iinfo(x.dtype).min
        padding_arr = np.full((*x.shape[:axis], padding, *x.shape[axis + 1:]),
                              fill_value=fill_value, dtype=x.dtype)
        x = np.concatenate([padding_arr, x, padding_arr], axis=axis)
    a_sliding = sliding_window_1d(x, kernel_size, stride, axis)
    return np.nanmax(a_sliding, axis=-1)


def max_pool_nd(x: np.ndarray, kernel_size: Tuple[int, ...],
                stride: Tuple[int, ...], padding: Tuple[int, ...],
                axis: Tuple[int, ...]) -> np.ndarray:
    for i in range(len(axis)):
        x = max_pool_1d(x, kernel_size[i], stride[i], padding[i], axis[i])
    return x


def max_pool_2d(x: np.ndarray, kernel_size, stride, padding,
                axis: Tuple[int, int] = (-2, -1)):
    if isinstance(kernel_size, Number):
        kernel_size = (kernel_size, kernel_size)
    if isinstance(stride, Number):
        stride = (stride, stride)
    if isinstance(padding, Number):
        padding = (padding, padding)
    return max_pool_nd(x, kernel_size, stride, padding, axis)


def _triangulate(faces: np.ndarray) -> np.ndarray:
    """quad (T,4) -> triangles (2T,3); same convention as utils3d mesh.triangulate"""
    return np.stack([faces[:, [0, 1, 2]], faces[:, [0, 2, 3]]], axis=1).reshape(-1, 3)


def _remove_unreferenced_vertices(faces: np.ndarray, *attrs: np.ndarray,
                                  return_indices: bool = False):
    """Drop vertices not referenced by any face and reindex. Returns
    (faces, *attrs[, indices]) matching utils3d's calling convention."""
    unique, inverse = np.unique(faces, return_inverse=True)
    faces = inverse.reshape(faces.shape).astype(np.int32)
    ret = [faces, *(a[unique] for a in attrs)]
    if return_indices:
        ret.append(unique.astype(np.int32))
    return tuple(ret)


# --- grafted functions (verbatim semantics from 3913c65) ---------------------

@no_warnings(category=RuntimeWarning)
def depth_edge(depth: np.ndarray, atol: float = None, rtol: float = None,
               kernel_size: int = 3, mask: np.ndarray = None) -> np.ndarray:
    """Edge mask of a depth map: pixels whose neighbors differ in depth."""
    if mask is None:
        diff = (max_pool_2d(depth, kernel_size, stride=1, padding=kernel_size // 2)
                + max_pool_2d(-depth, kernel_size, stride=1, padding=kernel_size // 2))
    else:
        diff = (max_pool_2d(np.where(mask, depth, -np.inf), kernel_size,
                            stride=1, padding=kernel_size // 2)
                + max_pool_2d(np.where(mask, -depth, -np.inf), kernel_size,
                              stride=1, padding=kernel_size // 2))
    edge = np.zeros_like(depth, dtype=bool)
    if atol is not None:
        edge |= diff > atol
    if rtol is not None:
        edge |= diff / depth > rtol
    return edge


@no_warnings(category=RuntimeWarning)
def normals_edge(normals: np.ndarray, tol: float, kernel_size: int = 3,
                 mask: np.ndarray = None) -> np.ndarray:
    """Edge mask from a normal map; tol in degrees."""
    assert normals.ndim >= 3 and normals.shape[-1] == 3, \
        "normal should be of shape (..., height, width, 3)"
    normals = normals / (np.linalg.norm(normals, axis=-1, keepdims=True) + 1e-12)
    padding = kernel_size // 2
    normals_window = sliding_window_2d(
        np.pad(normals, (*([(0, 0)] * (normals.ndim - 3)),
                         (padding, padding), (padding, padding), (0, 0)),
               mode='edge'),
        window_size=kernel_size, stride=1, axis=(-3, -2))
    if mask is None:
        angle_diff = np.arccos(
            (normals[..., None, None] * normals_window).sum(axis=-3)).max(axis=(-2, -1))
    else:
        mask_window = sliding_window_2d(
            np.pad(mask, (*([(0, 0)] * (mask.ndim - 3)),
                          (padding, padding), (padding, padding)), mode='edge'),
            window_size=kernel_size, stride=1, axis=(-3, -2))
        angle_diff = np.where(
            mask_window,
            np.arccos((normals[..., None, None] * normals_window).sum(axis=-3)),
            0).max(axis=(-2, -1))
    angle_diff = max_pool_2d(angle_diff, kernel_size, stride=1,
                             padding=kernel_size // 2)
    return angle_diff > np.deg2rad(tol)


@no_warnings(category=RuntimeWarning)
def points_to_normals(point: np.ndarray, mask: np.ndarray = None) -> np.ndarray:
    """Normal map from a point map, OpenGL identity-camera convention."""
    height, width = point.shape[-3:-1]
    has_mask = mask is not None
    if mask is None:
        mask = np.ones_like(point[..., 0], dtype=bool)
    mask_pad = np.zeros((height + 2, width + 2), dtype=bool)
    mask_pad[1:-1, 1:-1] = mask
    mask = mask_pad
    pts = np.zeros((height + 2, width + 2, 3), dtype=point.dtype)
    pts[1:-1, 1:-1, :] = point
    up = pts[:-2, 1:-1, :] - pts[1:-1, 1:-1, :]
    left = pts[1:-1, :-2, :] - pts[1:-1, 1:-1, :]
    down = pts[2:, 1:-1, :] - pts[1:-1, 1:-1, :]
    right = pts[1:-1, 2:, :] - pts[1:-1, 1:-1, :]
    normal = np.stack([
        np.cross(up, left, axis=-1),
        np.cross(left, down, axis=-1),
        np.cross(down, right, axis=-1),
        np.cross(right, up, axis=-1),
    ])
    normal = normal / (np.linalg.norm(normal, axis=-1, keepdims=True) + 1e-12)
    valid = np.stack([
        mask[:-2, 1:-1] & mask[1:-1, :-2],
        mask[1:-1, :-2] & mask[2:, 1:-1],
        mask[2:, 1:-1] & mask[1:-1, 2:],
        mask[1:-1, 2:] & mask[:-2, 1:-1],
    ]) & mask[None, 1:-1, 1:-1]
    normal = (normal * valid[..., None]).sum(axis=0)
    normal = normal / (np.linalg.norm(normal, axis=-1, keepdims=True) + 1e-12)
    if has_mask:
        normal_mask = valid.any(axis=0)
        normal = np.where(normal_mask[..., None], normal, 0)
        return normal, normal_mask
    return normal


def image_uv(height: int, width: int, left: int = None, top: int = None,
             right: int = None, bottom: int = None,
             dtype: np.dtype = np.float32) -> np.ndarray:
    """Image-space UV grid in [0,1]; shape (height, width, 2)."""
    if left is None:
        left = 0
    if top is None:
        top = 0
    if right is None:
        right = width
    if bottom is None:
        bottom = height
    u = np.linspace((left + 0.5) / width, (right - 0.5) / width,
                    right - left, dtype=dtype)
    v = np.linspace((top + 0.5) / height, (bottom - 0.5) / height,
                    bottom - top, dtype=dtype)
    u, v = np.meshgrid(u, v, indexing='xy')
    return np.stack([u, v], axis=2)


def image_mesh(*image_attrs: np.ndarray, mask: np.ndarray = None,
               tri: bool = False, return_indices: bool = False):
    """Mesh from image pixel-uv vertices + grid faces; optionally masked."""
    assert (len(image_attrs) > 0) or (mask is not None), \
        "At least one of image_attrs or mask should be provided"
    height, width = (next(iter(image_attrs)).shape[:2]
                     if mask is None else mask.shape)
    assert all(img.shape[:2] == (height, width) for img in image_attrs), \
        "All image_attrs should have the same shape"
    row_faces = np.stack([
        np.arange(0, width - 1, dtype=np.int32),
        np.arange(width, 2 * width - 1, dtype=np.int32),
        np.arange(1 + width, 2 * width, dtype=np.int32),
        np.arange(1, width, dtype=np.int32)], axis=1)
    faces = (np.arange(0, (height - 1) * width, width, dtype=np.int32)
             [:, None, None] + row_faces[None, :, :]).reshape((-1, 4))
    if mask is None:
        if tri:
            faces = _triangulate(faces)
        ret = [faces, *(img.reshape(-1, *img.shape[2:]) for img in image_attrs)]
        if return_indices:
            ret.append(np.arange(height * width, dtype=np.int32))
        return tuple(ret)
    quad_mask = (mask[:-1, :-1] & mask[1:, :-1]
                 & mask[1:, 1:] & mask[:-1, 1:]).ravel()
    faces = faces[quad_mask]
    if tri:
        faces = _triangulate(faces)
    return _remove_unreferenced_vertices(
        faces, *(x.reshape(-1, *x.shape[2:]) for x in image_attrs),
        return_indices=return_indices)


GRAFTED = ["depth_edge", "normals_edge", "points_to_normals",
           "image_uv", "image_mesh"]
