"""Pengujian unit. np.linalg dipakai HANYA sebagai pembanding (oracle), bukan di kode utama."""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rektifikasi import linsolve as ls
from rektifikasi.corners import largest_component, order_corners, otsu_threshold
from rektifikasi.homography import apply_homography, build_system, solve_homography
from rektifikasi.warp import inverse_warp, sample_bilinear


def random_system(n, seed):
    rng = np.random.default_rng(seed)
    return rng.normal(size=(n, n)), rng.normal(size=n)


@pytest.mark.parametrize("n", [2, 3, 5, 8, 12])
@pytest.mark.parametrize("pivoting", [True, False])
def test_gauss_matches_reference(n, pivoting):
    A, b = random_system(n, n)
    x = ls.gauss_solve(A, b, pivoting=pivoting)
    np.testing.assert_allclose(x, np.linalg.solve(A, b), rtol=1e-7, atol=1e-9)


@pytest.mark.parametrize("n", [2, 3, 5, 8, 12])
def test_lu_factorisation_and_solve(n):
    A, b = random_system(n, 100 + n)
    L, U, perm = ls.lu_decompose(A)
    np.testing.assert_allclose(A[perm], L @ U, atol=1e-10)           # P A = L U
    assert np.allclose(np.tril(L), L) and np.allclose(np.diag(L), 1)  # L bawah, diagonal 1
    assert np.allclose(np.triu(U), U)                                 # U atas
    np.testing.assert_allclose(ls.lu_solve(L, U, perm, b), np.linalg.solve(A, b), rtol=1e-7, atol=1e-9)


def test_naive_gauss_fails_on_zero_pivot_but_pivoting_works():
    A = np.array([[0.0, 1.0], [1.0, 1.0]])
    b = np.array([1.0, 2.0])
    with pytest.raises(ls.SingularMatrixError):
        ls.gauss_solve(A, b, pivoting=False)
    np.testing.assert_allclose(ls.gauss_solve(A, b, pivoting=True), [1.0, 1.0])


def test_singular_matrix_detected():
    A = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 0.0, 1.0]])
    with pytest.raises(ls.SingularMatrixError):
        ls.gauss_solve(A, np.ones(3))
    with pytest.raises(ls.SingularMatrixError):
        ls.lu_decompose(A)


def test_inverse_and_condition_number():
    A, _ = random_system(6, 7)
    for inv in (ls.invert_lu(A), ls.invert_gauss(A)):
        np.testing.assert_allclose(A @ inv, np.eye(6), atol=1e-9)
    assert ls.cond1(np.eye(4)) == pytest.approx(1.0)
    assert ls.cond1(A) == pytest.approx(np.linalg.cond(A, 1), rel=1e-6)


def test_operation_count_is_cubic():
    # eliminasi: ~ n^3/3 perkalian/pembagian
    for n in (8, 16, 32):
        A = np.random.default_rng(n).normal(size=(n, n)) + n * np.eye(n)
        c = ls.OpCounter()
        ls.lu_decompose(A, counter=c)
        assert abs(c.muldiv - (n ** 3 - n) / 3) <= n * n


def test_lu_inverse_is_cheaper_than_repeated_gauss():
    A, _ = random_system(16, 3)
    c1, c2 = ls.OpCounter(), ls.OpCounter()
    ls.invert_lu(A, counter=c1)
    ls.invert_gauss(A, counter=c2)
    assert c1.flops < c2.flops


# ---------------------------------------------------------------- homografi
SQUARE = np.array([[0, 0], [99, 0], [99, 149], [0, 149]], dtype=float)
QUAD = np.array([[130, 80], [410, 120], [380, 470], [90, 400]], dtype=float)


@pytest.mark.parametrize("method", ["lu", "gauss"])
@pytest.mark.parametrize("normalize", [False, True])
def test_homography_maps_the_four_points(method, normalize):
    H, info = solve_homography(SQUARE, QUAD, method=method, normalize=normalize)
    np.testing.assert_allclose(apply_homography(H, SQUARE), QUAD, atol=1e-6)
    assert H[2, 2] == pytest.approx(1.0)


def test_system_layout():
    A, b = build_system(SQUARE, QUAD)
    assert A.shape == (8, 8) and b.shape == (8,)
    H, info = solve_homography(SQUARE, QUAD)
    np.testing.assert_allclose(A @ info["h"], b, atol=1e-8)


def test_methods_agree():
    H1, _ = solve_homography(SQUARE, QUAD, method="lu")
    H2, _ = solve_homography(SQUARE, QUAD, method="gauss")
    np.testing.assert_allclose(H1, H2, rtol=1e-9)


def test_collinear_points_are_singular():
    bad = np.array([[0, 0], [10, 10], [20, 20], [30, 30]], dtype=float)
    with pytest.raises(ls.SingularMatrixError):
        solve_homography(SQUARE, bad)


def test_naive_fails_with_origin_corner_and_pivoting_is_fine():
    with pytest.raises(ls.SingularMatrixError):
        solve_homography(SQUARE, QUAD, method="gauss_naive", tol=0.0)
    solve_homography(SQUARE, QUAD, method="gauss", tol=0.0)


# ---------------------------------------------------------------- warping
def test_bilinear_exact_for_linear_function():
    yy, xx = np.mgrid[0:20, 0:30].astype(float)
    img = 3 * xx - 2 * yy + 7
    x = np.array([0.3, 5.5, 28.9, 10.0])
    y = np.array([0.7, 3.2, 18.5, 19.0])
    np.testing.assert_allclose(sample_bilinear(img, x, y), 3 * x - 2 * y + 7, atol=1e-9)


def test_identity_warp_returns_same_image():
    img = np.random.default_rng(0).integers(0, 255, size=(30, 40, 3)).astype(np.uint8)
    out = inverse_warp(img, np.eye(3), (40, 30))
    np.testing.assert_allclose(out, img, atol=1e-9)


# ---------------------------------------------------------------- sudut
def test_otsu_on_bimodal():
    g = np.concatenate([np.full(500, 40.0), np.full(500, 200.0)])
    assert 40 <= otsu_threshold(g) < 200


def test_largest_component():
    m = np.zeros((10, 10), bool)
    m[1:3, 1:3] = True      # 4 piksel
    m[5:9, 5:9] = True      # 16 piksel
    c = largest_component(m)
    assert c.sum() == 16 and c[6, 6] and not c[1, 1]


def test_order_corners():
    pts = np.array([[10, 90], [90, 10], [10, 10], [90, 90]], float)
    np.testing.assert_allclose(order_corners(pts), [[10, 10], [90, 10], [90, 90], [10, 90]])
