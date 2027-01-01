# pyBigKinds

pyBigKinds는 한국 언론의 빅데이터 저장소인 BigKinds에서 추출한 데이터를 **코드 없이(No-Code) 웹 앱으로**, 또는 low-code Python 함수로 분석할 수 있게 만든 툴입니다.

## Requirements

- Python >= 3.10
- 한글 폰트: Windows(맑은 고딕)와 macOS(AppleGothic)는 기본 폰트를 사용합니다.
  Linux에서는 `NanumGothic`(예: `sudo apt-get install fonts-nanum`) 등 한글 폰트를
  설치해야 워드클라우드와 그래프의 한글이 정상 출력됩니다.

## Installation

- macOS

  ```bash
  python3 -m pip install pyBigKinds
  ```
- Windows, linux

  ```bash
  python -m pip install pyBigKinds
  ```

## No-Code 앱 (v2.0+)

```bash
python -m pip install "pyBigKinds[app]"
pybigkinds app
```

브라우저가 열리면(열리지 않으면 <http://127.0.0.1:8050> 접속) BigKinds에서 내려받은 xlsx를 업로드하세요. 앱은 내 컴퓨터에서만 실행되며, 포트는 `pybigkinds app --port 8060`처럼 바꿀 수 있습니다.

- BigKinds는 한 번에 20,000건까지만 내보내므로, 기간을 나눠 받은 **여러 파일을 한꺼번에 올리면** 하나로 합쳐집니다. 파일 사이에 겹친 기사는 자동으로 제거됩니다.
- 개요(언론사별 기사 수·기간), 키워드 빈도·워드클라우드, TF-IDF, 군집·차원축소 탭을 제공합니다.
- 모든 표는 CSV, 그림은 PNG로 내려받을 수 있습니다.

## Extras

| 설치                            | 포함                                         |
| ------------------------------- | -------------------------------------------- |
| `pip install pyBigKinds`        | 전처리·빈도·TF-IDF·군집·차원축소·시각화 |
| `pip install "pyBigKinds[app]"` | + No-Code 웹 앱 (Dash)                       |

## v2.1 변경 사항

- **제거:** `lda()`, `association()`과 `[ml]`, `[all]` extra를 더 이상 지원하지 않습니다. 필요하면 `pyBigKinds<2.1`을 사용하거나 `tomotopy`, `mlxtend`를 직접 사용하세요.
- 웹 앱을 Streamlit에서 Dash로 교체했습니다. 분석 결과가 다운로드 후에도 화면에 유지됩니다.
- 키워드가 비어 있는 기사가 있어도 오류 없이 분석합니다.
- `tfidf_vector(df, sparse=True)`로 희소 행렬을 받을 수 있고, 군집·차원축소 함수가 이를 그대로 받습니다. 대용량 데이터에서 메모리를 크게 줄여줍니다.
- `t_sne()`, `lsa()`에 `random_state`(기본값 123)를 추가해 결과를 재현할 수 있습니다.
- scikit-learn 1.5 이상이 필요합니다.

## Usage (Python)

```python
import pyBigKinds as bk

# 여러 파일 병합 + 중복 제거
df = bk.read_bigkinds(["2023_01-06.xlsx", "2023_07-12.xlsx"])
```

```python
import pyBigKinds as bk

bk.press_counter(df)
#   언론사	기사
# 0	경향신문	938
# 1	중앙일보	922
# 2	한겨레	659
# 3	동아일보	614
# 4	조선일보	611
```

```python
import pyBigKinds as bk

# show=False이면 그림을 띄우지 않고 matplotlib Figure를 반환합니다
fig = bk.top_words(df, "중앙일보", show=False)
fig.savefig("top_words.png")
```

## License

[MIT](https://choosealicense.com/licenses/mit/)

## you have some issue?

사용 중 문제 발생 시, 해당 Repo issue에 등록해주세요.
