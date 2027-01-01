import base64
import contextvars
import pathlib

import pandas as pd
import pytest

pytest.importorskip("dash")
pytest.importorskip("dash_ag_grid")
from dash._callback_context import context_value  # noqa: E402
from dash._utils import AttributeDict  # noqa: E402

from pyBigKinds import __main__ as cli  # noqa: E402
from pyBigKinds import app as web  # noqa: E402

XLSX = pathlib.Path("test/test.xlsx").read_bytes()


def _content(data):
    return "data:application/octet-stream;base64," + base64.b64encode(data).decode()


def _triggered(prop_id, func, *args):
    """Calls a callback as if `prop_id` had fired."""
    def run():
        context_value.set(AttributeDict(triggered_inputs=[{"prop_id": prop_id, "value": 1}]))
        return func(*args)
    return contextvars.copy_context().run(run)


@pytest.fixture
def loaded(monkeypatch):
    monkeypatch.setitem(web.STATE, "data", None)
    return web.load([_content(XLSX)] * 2, ["a.xlsx", "b.xlsx"], None)


def test_layout_is_served():
    client = web.app.server.test_client()
    assert client.get("/_dash-layout").status_code == 200
    assert client.get("/_dash-dependencies").status_code == 200


def test_load_merges_files(loaded):
    assert len(web.STATE["data"]) == 31
    assert "중복 제거 31건" in str(loaded[0])
    assert loaded[1] == 1


def test_bad_file_is_reported_and_keeps_data(loaded):
    for bad in (b"not an xlsx", XLSX[:2000]):
        out = web.load([_content(bad)], ["bad.xlsx"], 1)
        assert "bad.xlsx" in str(out[0])
    assert len(web.STATE["data"]) == 31


def test_tabs(loaded):
    press = web.press_options(1, [])[1]
    for result in (
        web.overview(1, []),
        web.keywords(1, [press], ["unique"]),
        web.keywords(1, [], []),
        web.press_figures(1, press, 25),
        web.tfidf(1, []),
    ):
        assert "분석할 수 없습니다" not in str(result)
        assert "다운로드" in str(result)


@pytest.mark.parametrize("method,reducer", [("K-means", "PCA"), ("DBSCAN", "t-SNE")])
def test_cluster(loaded, method, reducer):
    args = (1, 1, [], method, 3, 0.5, 5, reducer)
    assert "clusters.csv" in str(_triggered("run-cluster.n_clicks", web.cluster, *args))
    # changing the filter clears the stale result
    assert _triggered("presses.value", web.cluster, *args) is None


def test_analysis_error_is_shown(loaded):
    args = (1, 1, [], "K-means", 50, 0.5, 5, "PCA")  # more clusters than articles
    assert "분석할 수 없습니다" in str(_triggered("run-cluster.n_clicks", web.cluster, *args))


def test_articles_without_keywords(loaded):
    web.STATE["data"] = web.STATE["data"].assign(키워드=None)
    press = web.press_options(1, [])[1]
    assert "분석할 수 없습니다" in str(web.press_figures(1, press, 25))
    assert "분석할 수 없습니다" in str(web.tfidf(1, []))
    assert web.keywords(1, [], []) is not None


@pytest.mark.parametrize("button,name", [("save-xlsx", "bigkinds_merged.xlsx"), ("save-csv", "bigkinds_merged.csv")])
def test_save(loaded, tmp_path, button, name):
    out = _triggered(f"{button}.n_clicks", web.save, 1, 1, [])
    assert out["filename"] == name
    path = tmp_path / name
    path.write_bytes(base64.b64decode(out["content"]))
    saved = pd.read_excel(path) if name.endswith("xlsx") else pd.read_csv(path)
    assert len(saved) == 31


def test_cli_rejects_unknown_command(capsys):
    with pytest.raises(SystemExit) as e:
        cli.main([])
    assert e.value.code == 2
    assert "usage" in capsys.readouterr().err
