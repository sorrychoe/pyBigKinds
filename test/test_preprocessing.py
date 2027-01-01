# pylint: disable=E721

import numpy as np
import pandas as pd
import pytest

from pyBigKinds import *


@pytest.fixture(scope="module")
def dataframe():
    df = pd.read_excel("test/test.xlsx")
    return df


def test_keyword_dataframe(dataframe):
    data = keyword_dataframe(dataframe)
    assert data.columns[0] == '단어'
    assert data.columns[1] == '빈도'
    assert data['빈도'].max() == data['빈도'][0]


def test_keyword_dataframe_no_duplicated(dataframe):
    data = keyword_dataframe_no_duplicated(dataframe)
    assert data.columns[0] == '단어'
    assert data.columns[1] == '빈도'
    assert data['빈도'].max() == data['빈도'][0]


def test_tfidf(dataframe):
    df = tfidf(dataframe)
    assert df.columns[0] == '단어'
    assert df.columns[1] == '빈도'
    assert df['빈도'].max() == df['빈도'][0]


def test_tfidf_vector(dataframe):
    vector = tfidf_vector(dataframe)
    assert type(vector) == np.ndarray
    # one row per document; vocabulary size depends on the tokenizer version
    assert vector.shape[0] == len(dataframe)
    assert vector.shape[1] > 0


def test_normalize_vector(dataframe):
    vector = tfidf_vector(dataframe)
    normal = normalize_vector(vector)
    assert normal.shape == vector.shape


def test_articles_without_keywords(dataframe):
    df = dataframe.copy()
    df.loc[0, "키워드"] = None
    assert len(keyword_parser(keyword_list(df))) == len(df)
    assert "" not in set(keyword_dataframe(df)["단어"])
    assert not tfidf(df).empty
    # rows stay aligned with the articles, so cluster labels can be joined back
    assert tfidf_vector(df).shape[0] == len(df)
    df["키워드"] = None
    assert keyword_dataframe_no_duplicated(df).empty
