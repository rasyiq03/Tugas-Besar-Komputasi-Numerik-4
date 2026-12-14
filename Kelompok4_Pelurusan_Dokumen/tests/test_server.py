"""Uji lapisan web: web/server.py hanya meneruskan ke paket rektifikasi, jadi hasilnya harus sama dengan Python murni."""

import importlib.util
import json
import os

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(__file__))
spec = importlib.util.spec_from_file_location("demo_server", os.path.join(ROOT, "web", "server.py"))
srv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(srv)
srv.CATALOG.update(srv.build_catalog())


def a4_params(**kw):
    s = srv.CATALOG["a4_tilt35"]
    return {"id": "a4_tilt35", "corners": s["corners"], "ratio": "doc", "method": "lu", **kw}


def test_catalog_has_three_synthetic_and_fourteen_real():
    kinds = [s["kind"] for s in srv.CATALOG.values()]
    assert kinds.count("sintetis") == 3 and kinds.count("nyata") == 14


def test_rectify_matches_pure_python_pipeline():
    r = srv.api_rectify(a4_params())
    s = srv.CATALOG["a4_tilt35"]
    dw, dh = s["doc"]["w"], s["doc"]["h"]
    H, _ = srv.solve_homography(srv.rect_target(dw, dh), np.array(s["corners"]), method="lu")
    np.testing.assert_allclose(r["H"], H, rtol=0, atol=1e-12)
    assert r["residual"] < 1e-9 and r["cond_raw"] > 1e6 and 10 < r["cond_hart"] < 20
    assert abs(r["psnr"] - 22.34) < 0.01
    assert r["delta"] < 1e-9                       # Gauss dan LU sama


def test_naive_method_reports_singular_pivot():
    with pytest.raises(srv.Fail) as e:
        srv.api_rectify(a4_params(method="gauss_naive"))
    assert "pivot ke-0" in e.value.title
    with pytest.raises(srv.Fail) as e:
        srv.api_rectify(a4_params(method="lu_naive", normalize=True))
    assert "pivot ke-1" in e.value.title


def test_collinear_corners_rejected():
    with pytest.raises(srv.Fail):
        srv.api_rectify(a4_params(corners=[[0, 0], [10, 10], [20, 20], [30, 5]]))


def test_spl_detail_is_consistent():
    r = srv.api_spl(a4_params(normalize=True))
    assert r["pa_lu_err"] < 1e-12 and r["dh"] < 1e-9 and len(r["trace"]) == 7
    assert r["cond_raw"] / r["cond_hart"] > 1000


def test_selftest_all_pass():
    assert all(t["ok"] for t in srv.api_selftest({})["tests"])


def test_json_sanitises_nan_and_numpy():
    out = json.dumps(srv.clean({"a": np.float64("nan"), "b": np.arange(3), "c": [np.inf, np.float32(1.5)]}), allow_nan=False)
    assert json.loads(out) == {"a": None, "b": [0, 1, 2], "c": [None, 1.5]}
