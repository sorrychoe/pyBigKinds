# pylint: disable=E721

import numpy as np
import pandas as pd
import pytest

from pyBigKinds import *


@pytest.fixture(scope="module")
def vector():
    df = pd.read_excel("test/test.xlsx")
    vector = tfidf_vector(df)
    return vector


@pytest.fixture(scope="module")
def dataframe():
    df = pd.read_excel("test/test.xlsx")
    return df


def test_press_counter(dataframe):
    counter = press_counter(dataframe)
    assert counter.columns[0] == '언론사'
    assert counter.columns[1] == '기사'
    assert counter['기사'].max() == counter['기사'][0]


def test_pca(vector):
    pca_df = pca(vector)

    assert pca_df.columns[0] == 'component 0'
    assert pca_df.columns[1] == 'component 1'
    assert pca_df.shape == (31, 2)


def test_nmf(vector):
    nmf_df = nmf(vector)

    assert nmf_df.columns[0] == 'component 0'
    assert nmf_df.columns[1] == 'component 1'
    assert nmf_df.shape == (31, 2)


def test_t_sne(vector):
    tsne_df = t_sne(vector, 100)

    assert tsne_df.columns[0] == 'component 0'
    assert tsne_df.columns[1] == 'component 1'
    assert tsne_df.shape == (31, 2)


def test_lsa(vector):
    lsa_df = lsa(vector)

    assert lsa_df.columns[0] == 'component 0'
    assert lsa_df.columns[1] == 'component 1'
    assert lsa_df.shape == (31, 2)


def test_kmeans(vector):
    cluster = kmeans(vector, 3, random_state=1000)
    assert type(cluster) == np.ndarray
    assert sum(np.unique(cluster)) == 3


def test_dbscan(vector):
    cluster = dbscan(vector, 0.1, 1)
    assert type(cluster) == np.ndarray


def test_meanshift(vector):
    cluster = meanshift(vector)
    assert type(cluster) == np.ndarray
    # exact cluster count depends on the scikit-learn version; only assert
    # that every sample got a label and at least one cluster was found
    assert cluster.shape == (vector.shape[0],)
    assert len(np.unique(cluster)) >= 1


def test_day_range_returns_bounds(dataframe):
    assert day_range(dataframe) == (dataframe["일자"].min(), dataframe["일자"].max())


@pytest.mark.parametrize("reduce", [pca, nmf, t_sne, lsa])
def test_sparse_input_and_reproducible(dataframe, reduce):
    vec = normalize_vector(tfidf_vector(dataframe, sparse=True))
    first = reduce(vec)
    assert first.shape == (31, 2)
    pd.testing.assert_frame_equal(first, reduce(vec))


def test_sparse_clustering_matches_dense(dataframe, vector):
    vec = tfidf_vector(dataframe, sparse=True)
    assert np.allclose(vec.toarray(), vector)
    assert (kmeans(vec, 3) == kmeans(vector, 3)).all()
    assert (dbscan(vec, 1.2, 2) == dbscan(vector, 1.2, 2)).all()
    assert (meanshift(vec) == meanshift(vector)).all()
