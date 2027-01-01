"""
No-code web app for BigKinds data. Run with ``pybigkinds app``.

Every computation calls a public pyBigKinds function, so anything done here can be
reproduced in Python code.
"""
# pylint: disable=C0116, C0413, C2401, R0913, R0917  # callbacks take one argument per input
import base64
import functools
import io
import threading
import zipfile

import matplotlib

matplotlib.use("Agg")  # callbacks run in server threads, where GUI backends fail

import dash_ag_grid as dag  # noqa: E402
import plotly.express as px  # noqa: E402
from dash import Dash, Input, Output, State, ctx, dcc, html, no_update  # noqa: E402
from dash.exceptions import PreventUpdate  # noqa: E402

import pyBigKinds as bk  # noqa: E402

# ponytail: one dataset per process, since the app is a local single-user tool;
# key this by session id if it is ever hosted for several users.
STATE = {"data": None}
PLOT_LOCK = threading.Lock()  # pyplot is not thread-safe

app = Dash(__name__, title="PyBigKinds", update_title="계산 중...")


# ---------- helpers ----------
def selected(presses):
    """The loaded articles, limited to `presses` (none selected = all)."""
    df = STATE["data"]
    if df is None:
        raise PreventUpdate
    return df[df["언론사"].isin(presses)].reset_index(drop=True) if presses else df


def message(text):
    return html.P(text, role="alert", style={"color": "#b00020"})


def show_errors(func):
    """Shows a ValueError (too few articles, no keywords, ...) in place of the result."""
    @functools.wraps(func)
    def wrapper(*args):
        try:
            return func(*args)
        except ValueError as e:
            return message(f"분석할 수 없습니다: {e}")
    return wrapper


def data_uri(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def table(df, file_name):
    # utf-8-sig so Excel opens Korean text correctly
    return html.Div([
        dag.AgGrid(
            rowData=df.to_dict("records"),
            columnDefs=[{"field": c} for c in df.columns],
            defaultColDef={"filter": True, "flex": 1},
        ),
        html.A(
            "CSV 다운로드",
            href=data_uri(df.to_csv(index=False).encode("utf-8-sig"), "text/csv"),
            download=file_name,
        ),
    ])


def image(draw, file_name, alt):
    """Renders the Figure returned by `draw()` as an image with a PNG download link."""
    buf = io.BytesIO()
    with PLOT_LOCK:
        draw().savefig(buf, format="png", dpi=200, bbox_inches="tight")
    src = data_uri(buf.getvalue(), "image/png")
    return html.Div([
        html.Img(src=src, alt=alt, style={"width": "100%"}),
        html.Br(),
        html.A("PNG 다운로드", href=src, download=file_name),
    ])


# ---------- layout ----------
def field(label, component, component_id):
    return html.Div(
        [html.Label(label, htmlFor=component_id), component], style={"margin": "12px 0"},
    )


def number(component_id, value, low, high, step):
    return dcc.Input(
        id=component_id, type="number", value=value, min=low, max=high, step=step,
    )


SIDEBAR = html.Div(
    [
        html.H2("PyBigKinds"),
        dcc.Upload(
            "BigKinds xlsx 선택 또는 끌어놓기 (여러 개 가능)",
            id="upload",
            multiple=True,
            accept=".xlsx",
            style={"border": "1px dashed #888", "borderRadius": "6px", "padding": "20px"},
        ),
        dcc.Loading(html.Div(id="status")),
        html.Div(
            [
                field(
                    "언론사 필터",
                    dcc.Dropdown(id="presses", multi=True, placeholder="전체 언론사"),
                    "presses",
                ),
                html.P("현재 선택된 기사 내려받기"),
                html.Button("xlsx", id="save-xlsx"),
                html.Button("CSV", id="save-csv"),
                dcc.Loading(dcc.Download(id="download")),
            ],
            id="filters",
            hidden=True,
        ),
    ],
    style={"width": "280px", "flexShrink": 0},
)

KEYWORDS_TAB = [
    dcc.Checklist(
        [{"label": "기사 내 중복 키워드는 한 번만 세기", "value": "unique"}],
        ["unique"],
        id="per-doc",
    ),
    dcc.Loading(html.Div(id="keywords")),
    field("언론사별 시각화", dcc.Dropdown(id="press", clearable=False), "press"),
    field("상위 단어 수", dcc.Slider(5, 100, 5, value=25, id="top-n"), "top-n"),
    dcc.Loading(html.Div(id="press-figures")),
]

CLUSTER_TAB = [
    field("군집 방법", dcc.RadioItems(["K-means", "DBSCAN"], "K-means", id="method"), "method"),
    html.Div(field("군집 수 (k)", number("k", 3, 2, 50, 1), "k"), id="kmeans-options"),
    html.Div(
        [
            field("eps", number("eps", 0.5, 0.01, 10, 0.01), "eps"),
            field("min_samples", number("min-samples", 5, 1, 100, 1), "min-samples"),
        ],
        id="dbscan-options",
        hidden=True,
    ),
    field("차원축소", dcc.RadioItems(["PCA", "t-SNE"], "PCA", id="reducer"), "reducer"),
    html.Button("실행", id="run-cluster"),
    dcc.Loading(html.Div(id="cluster")),
]

app.layout = html.Div(
    [
        dcc.Store(id="version"),  # changes on every upload, so each tab recomputes
        SIDEBAR,
        html.Div(
            [
                html.Div(
                    [
                        html.H1("BigKinds 뉴스 데이터 분석"),
                        html.P(
                            "왼쪽에서 BigKinds에서 내려받은 xlsx 파일을 올려주세요. 20,000건이 넘으면 "
                            "기간을 나눠 받은 여러 파일을 한꺼번에 선택하면 됩니다.",
                        ),
                    ],
                    id="intro",
                ),
                html.Div(
                    dcc.Tabs(
                        [
                            dcc.Tab(dcc.Loading(html.Div(id="overview")), label="개요"),
                            dcc.Tab(KEYWORDS_TAB, label="키워드"),
                            dcc.Tab(dcc.Loading(html.Div(id="tfidf")), label="TF-IDF"),
                            dcc.Tab(CLUSTER_TAB, label="군집·차원축소"),
                        ],
                    ),
                    id="tabs",
                    hidden=True,
                ),
            ],
            style={"flex": 1, "minWidth": 0},
        ),
    ],
    style={"display": "flex", "gap": "32px", "padding": "16px", "fontFamily": "sans-serif"},
)


# ---------- data ----------
@app.callback(
    Output("status", "children"),
    Output("version", "data"),
    Output("presses", "options"),
    Output("presses", "value"),
    Output("filters", "hidden"),
    Output("tabs", "hidden"),
    Output("intro", "hidden"),
    Input("upload", "contents"),
    State("upload", "filename"),
    State("version", "data"),
    prevent_initial_call=True,
)
def load(contents, names, version):
    if not contents:
        raise PreventUpdate
    frames, lines = [], []
    for name, content in zip(names, contents):
        buf = io.BytesIO(base64.b64decode(content.split(",", 1)[1]))
        buf.name = name
        try:
            frames.append(bk.read_bigkinds(buf))  # validates columns and names the bad file
        except (ValueError, KeyError, zipfile.BadZipFile) as e:
            text = str(e) if name in str(e) else f"{name}: xlsx 파일을 읽을 수 없습니다 ({e})"
            return message(text), *[no_update] * 6
        lines.append(html.Li(f"{name}: {len(frames[-1]):,}건"))
    data = bk.read_bigkinds(frames)
    if data.empty:
        return message("파일에 기사가 없습니다."), *[no_update] * 6

    STATE["data"] = data
    removed = sum(map(len, frames)) - len(data)
    status = [html.Ul(lines), html.P(f"병합 {len(data):,}건 · 중복 제거 {removed:,}건")]
    presses = sorted(data["언론사"].dropna().unique())
    return status, (version or 0) + 1, presses, [], False, False, True


@app.callback(
    Output("download", "data"),
    Input("save-xlsx", "n_clicks"),
    Input("save-csv", "n_clicks"),
    State("presses", "value"),
    prevent_initial_call=True,
)
def save(_xlsx, _csv, presses):
    df = selected(presses)
    if ctx.triggered_id == "save-xlsx":
        return dcc.send_data_frame(df.to_excel, "bigkinds_merged.xlsx", index=False)
    return dcc.send_bytes(df.to_csv(index=False).encode("utf-8-sig"), "bigkinds_merged.csv")


# ---------- tabs ----------
@app.callback(
    Output("overview", "children"), Input("version", "data"), Input("presses", "value"),
)
@show_errors
def overview(_version, presses):
    df = selected(presses)
    first, last = bk.day_range(df)
    counter = bk.press_counter(df)
    return [
        html.H3(f"기간: {first} ~ {last}"),
        dcc.Graph(figure=px.bar(counter, x="언론사", y="기사")),
        table(counter, "press_counter.csv"),
    ]


@app.callback(
    Output("keywords", "children"),
    Input("version", "data"),
    Input("presses", "value"),
    Input("per-doc", "value"),
)
@show_errors
def keywords(_version, presses, per_doc):
    count = bk.keyword_dataframe_no_duplicated if per_doc else bk.keyword_dataframe
    return table(count(selected(presses)), "keywords.csv")


@app.callback(
    Output("press", "options"),
    Output("press", "value"),
    Input("version", "data"),
    Input("presses", "value"),
)
def press_options(_version, presses):
    options = sorted(selected(presses)["언론사"].dropna().unique())
    return options, options[0] if options else None


@app.callback(
    Output("press-figures", "children"),
    Input("version", "data"),
    Input("press", "value"),
    Input("top-n", "value"),
)
@show_errors
def press_figures(_version, press, top_n):
    if not press:
        raise PreventUpdate
    # top_words() matches partial names; filter first so only this outlet is counted
    df = selected([press])
    return html.Div(
        [
            image(
                lambda: bk.top_words(df, press, top_n=top_n, show=False),
                "top_words.png", f"{press} 상위 {top_n}개 단어 막대그래프",
            ),
            image(
                lambda: bk.keywords_wordcloud(df, press, show=False),
                "wordcloud.png", f"{press} 키워드 워드클라우드",
            ),
        ],
        style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
    )


@app.callback(Output("tfidf", "children"), Input("version", "data"), Input("presses", "value"))
@show_errors
def tfidf(_version, presses):
    return table(bk.tfidf(selected(presses)), "tfidf.csv")


@app.callback(
    Output("kmeans-options", "hidden"), Output("dbscan-options", "hidden"), Input("method", "value"),
)
def cluster_options(method):
    return method != "K-means", method != "DBSCAN"


@app.callback(
    Output("cluster", "children"),
    Input("run-cluster", "n_clicks"),
    Input("version", "data"),
    Input("presses", "value"),
    State("method", "value"),
    State("k", "value"),
    State("eps", "value"),
    State("min-samples", "value"),
    State("reducer", "value"),
    prevent_initial_call=True,
)
@show_errors
def cluster(_clicks, _version, presses, method, k, eps, min_samples, reducer):
    if ctx.triggered_id != "run-cluster":
        return None  # the articles changed, so the old result no longer applies
    if None in ((k,) if method == "K-means" else (eps, min_samples)):
        return message("군집 설정값이 비어 있거나 허용 범위를 벗어났습니다.")
    df = selected(presses)
    vec = bk.normalize_vector(bk.tfidf_vector(df, sparse=True))
    labels = bk.kmeans(vec, k) if method == "K-means" else bk.dbscan(vec, eps, min_samples)
    points = bk.pca(vec) if reducer == "PCA" else bk.t_sne(vec)
    points["군집"] = labels
    result = df[["일자", "언론사", "제목"]].assign(군집=labels)
    return [
        image(
            lambda: bk.scatterplot(points, "군집", show=False),
            "cluster.png", f"{method} 군집 {reducer} 산점도",
        ),
        table(result, "clusters.csv"),
    ]
