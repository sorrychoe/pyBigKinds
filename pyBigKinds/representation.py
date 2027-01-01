# pylint: disable=E1101, C0301

import logging

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, KMeans, MeanShift, estimate_bandwidth
from sklearn.decomposition import NMF, PCA, TruncatedSVD
from sklearn.manifold import TSNE

from .base import _is_matrix

logger = logging.getLogger(__name__)


def day_range(df):
    """
    Logs the first and last date in the '일자' (date) column of a DataFrame.

    This function logs the minimum and maximum values from the '일자' column to display the range of dates in the dataset.

    Parameters:
    df (pandas.DataFrame): The input DataFrame containing a '일자' column with date values.

    Returns:
    tuple: (first day, last day).

    Raises:
    TypeError: If the input is not a pandas DataFrame.
    """
    if isinstance(df, pd.DataFrame):
        first, last = df["일자"].min(), df["일자"].max()
        logger.info("first day: %s, last day: %s", first, last)
        return first, last
    else:
        raise TypeError("input type is to be have to DataFrame")


def press_counter(df):
    """
    Counts the number of news articles by press company in the '언론사' column.

    This function counts the occurrences of each press company in the '언론사' column, then returns a DataFrame
    showing the press companies and the number of articles.

    Parameters:
    df (pandas.DataFrame): The input DataFrame containing an '언론사' column with press company names.

    Returns:
    pandas.DataFrame: A DataFrame with two columns - '언론사' (press company) and '기사' (number of articles).

    Raises:
    TypeError: If the input is not a pandas DataFrame.
    """
    if isinstance(df, pd.DataFrame):
        brod_df = (
            df["언론사"]
            .value_counts()
            .rename_axis("언론사")
            .reset_index(name="기사")
        )
        return brod_df
    else:
        raise TypeError("input type is to be have to DataFrame")


def pca(vec, random_state=123):
    """
    Performs Principal Component Analysis (PCA) on a vector to reduce its dimensions to 2 components.

    This function applies PCA to reduce the input vector to 2 dimensions, returning a DataFrame
    with the two principal components.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to perform PCA on.
    random_state (int, optional): The random seed for reproducibility. Default is 123.

    Returns:
    pandas.DataFrame: A DataFrame containing two columns - 'component 0' and 'component 1', representing the two PCA components.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        pca_df = PCA(n_components=2, random_state=random_state).fit_transform(vec)
        pca_df = pd.DataFrame(pca_df, columns=["component 0", "component 1"])

        return pca_df
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")


def nmf(vec, random_state=123):
    """
    Performs Non-Negative Matrix Factorization (NMF) to reduce the dimensionality of a vector.

    This function applies NMF to reduce the input vector to 2 dimensions, returning a DataFrame
    with two components.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to perform NMF on.
    random_state (int, optional): The random seed for reproducibility. Default is 123.

    Returns:
    pandas.DataFrame: A DataFrame containing two columns - 'component 0' and 'component 1', representing the two NMF components.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        nmf_df = NMF(
            n_components=2, random_state=random_state, init="random",
        ).fit_transform(vec)
        nmf_df = pd.DataFrame(nmf_df, columns=["component 0", "component 1"])

        return nmf_df
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")


def t_sne(vec, learning_rate=100, random_state=123):
    """
    Performs t-Distributed Stochastic Neighbor Embedding (t-SNE) to visualize high-dimensional data.

    This function applies t-SNE to reduce the input vector to 2 dimensions for visualization.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to perform t-SNE on.
    learning_rate (int, optional): The learning rate for the t-SNE algorithm. Default is 100.
    random_state (int, optional): The random seed for reproducibility. Default is 123.

    Returns:
    pandas.DataFrame: A DataFrame containing two columns - 'component 0' and 'component 1', representing the two t-SNE components.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        tsne = TSNE(
            n_components=2, learning_rate=learning_rate, init="random", random_state=random_state,
        ).fit_transform(vec)
        tsne_df = pd.DataFrame(tsne, columns=["component 0", "component 1"])
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")

    return tsne_df


def lsa(vec, random_state=123):
    """
    Performs Latent Semantic Analysis (LSA) using Truncated SVD on a vector to reduce its dimensions.

    This function applies LSA (via TruncatedSVD) to reduce the input vector to 2 dimensions.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to perform LSA on.
    random_state (int, optional): The random seed for reproducibility. Default is 123.

    Returns:
    pandas.DataFrame: A DataFrame containing two columns - 'component 0' and 'component 1', representing the two LSA components.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        svd = TruncatedSVD(n_components=2, random_state=random_state).fit_transform(vec)
        svd_df = pd.DataFrame(data=svd, columns=["component 0", "component 1"])
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")

    return svd_df


def kmeans(vec, k, random_state=123):
    """
    Applies K-Means clustering to a vector to group data into clusters.

    This function applies the K-Means algorithm to group the input data into 'k' clusters.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to cluster.
    k (int): The number of clusters to form.
    random_state (int, optional): The random seed for reproducibility. Default is 123.

    Returns:
    numpy.ndarray: The cluster labels for each data point.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        kmeans_model = KMeans(n_clusters=k, max_iter=1000, random_state=random_state)
        return kmeans_model.fit_predict(vec)
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")


def dbscan(vec, eps, min_samples, metric="euclidean"):
    """
    Applies Density-Based Spatial Clustering of Applications with Noise (DBSCAN) to a vector.

    This function applies DBSCAN to group the input data into clusters based on density.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to cluster.
    eps (float): The maximum distance between two samples for them to be considered as in the same neighborhood.
    min_samples (int): The number of samples in a neighborhood for a point to be considered as a core point.
    metric (str, optional): The distance metric used. Default is 'euclidean'.

    Returns:
    numpy.ndarray: The cluster labels for each data point.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        dbscan_model = DBSCAN(eps=eps, min_samples=min_samples, metric=metric)
        return dbscan_model.fit_predict(vec)
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")


def meanshift(vec, qt=0.25):
    """
    Applies Mean Shift clustering to a vector.

    This function applies Mean Shift clustering to group the input data into clusters.
    The bandwidth is automatically estimated based on the quantile value.

    Parameters:
    vec (numpy.ndarray or scipy.sparse matrix): The input array to cluster.
    qt (float, optional): The quantile to use for estimating the bandwidth. Default is 0.25.

    Returns:
    numpy.ndarray: The cluster labels for each data point.

    Raises:
    TypeError: If the input is not a numpy ndarray or scipy sparse matrix.
    """
    if _is_matrix(vec):
        if not isinstance(vec, np.ndarray):
            vec = vec.toarray()  # scikit-learn's MeanShift does not accept sparse input
        best_bandwidth = estimate_bandwidth(vec, quantile=qt)
        logger.info("best bandwidth for quantile %s: %s", qt, round(best_bandwidth, 2))

        ms_model = MeanShift(bandwidth=best_bandwidth)
        labels = ms_model.fit_predict(vec)
        logger.info("number of clusters: %d", len(np.unique(labels)))
        return labels
    else:
        raise TypeError("input type is to be have to ndarray or sparse matrix")
