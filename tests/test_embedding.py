import networkx as nx
import numpy as np
from karateclub import Node2Vec

from config.settings import GLOBAL_SEED


def test_cycle_embeddings():
    graph = nx.cycle_graph(10)
    model = Node2Vec(dimensions=8, workers=1, seed=GLOBAL_SEED)
    model.fit(graph)
    vectors = model.get_embedding()
    assert vectors.shape == (len(graph), 8)
    assert np.isfinite(vectors).all()
