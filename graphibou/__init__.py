"""Graphibou, a graph of elementary mathematical concepts, and its tools.

`load_nodes()` and `load_topics()` read the graph that comes with the package.
"""
from graphibou.loader import LANGUAGES, load_nodes, load_topics

__all__ = ["LANGUAGES", "load_nodes", "load_topics"]
