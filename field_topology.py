# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Read-only field topology metrics. Pure Python, no external dependencies.

Called once per half base breath (every BREATH_PERIOD/2 cycles) from run_report.py and
live_c2.py. Since v13.17 the field's own breath varies with its closures, so the
samples fall at varying phases of it; each carries its contraction.
Reads the contraction value and breath count directly from the field — no
hardcoded cycle arithmetic.

Excludes Zero Points from component and clustering metrics — they are universal
apparents that never enter as operands (TMC p.22).

Two depth measures:
- conflict depth: for each conflict construct, the deepest conflict recursion
  on its edges, the quantity the framework caps at the Adsurdic threshold
  (TMC p.41);
- genealogical depth (Genealogy): how many [::] generations separate a
  construct from what the field did not produce itself (percepts, anchors,
  approaches to the Sombunal), for "Depth implies recursive delay from origin"
  (Understanding_TMC p.72).

And the uncertainty of the instant (uncertainty_of_the_instant): what is still
in play (open BOTH channels, constructs not yet Apparent) and what has landed.

Does not mutate the field, seal proofs, or call the model.
"""

from collections import defaultdict
from collections.abc import Iterable
from collections.abc import Set as AbstractSet
from itertools import combinations
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    from Sirisys_Framework_v13_17 import ConcordancyField, ConcordancyOperator

STATES = ("TRUE", "FALSE", "BOTH", "NEITHER")
FOUNDATION = frozenset({"I::Am", "I::AmNot", "SYSTEM"})  # the anchors besides the Zero Points

Metrics = dict[str, Any]
Graph = dict[str, set[str]]


def uncertainty_of_the_instant(
    field: "ConcordancyField", zero_points: AbstractSet[str] = frozenset(), quantum: float = 12.0
) -> Metrics:
    """Read what is still in play at this instant, and what has landed.

    It follows the "Probabilistic Antennae" of Sirisys's public posts on X
    (Entry 902): to log the total uncertainty of a sum at a given instant, "the
    difference between when the coin has landed and while it remains flipping",
    held with tetralemmic (catuskotic) handlers instead of being resolved away.
    In the field the sum is the Net Sum of the cussive instant (TMC p.30): an
    open BOTH channel accumulates weight x both_age until it reaches the exchange
    quantum and closes, and each end then banks one [Ꮙ], half a unit (Half to
    Each, TMC pp.110, 114; Understanding_TMC p.65); a
    construct lands when it crystallizes, and an Apparent is incontrovertible
    (TMC p.14). So:

    - open, in_flight, progress: the BOTH channels still open, the exchange they
      carry in quanta (each one counts its share of the quantum, at most 1) and
      their mean progress toward closing: the coin still flipping;
    - landed: the share of constructs (anchors and Zero Points aside) that are
      Apparent at this instant;
    - held: how the edge weight is held across the four states (Zero Point
      edges aside). NEITHER is not uncertainty here: it is suspension, the state
      the unreal is born in and what the UCO's erosion leaves, not a coin still
      flipping (a channel that closes turns TRUE, existent: TMC p.25);
    - i_am: the state I::Am holds.

    A reading, not a law: nothing here reaches the dynamics. The quantum is the
    framework's TetralemmaEngine.EXCHANGE_QUANTUM (tests/test_tools.py checks the default).

    Returns:
        open, in_flight, progress, landed, held (by state) and i_am, as above.
    """
    weight: defaultdict[str, float] = defaultdict(float)
    open_progress: list[float] = []
    for e in field.edges:
        if e.src in zero_points or e.tgt in zero_points:
            continue
        weight[e.state.name] += e.weight
        if e.state.name == "BOTH":
            open_progress.append(min(1.0, e.weight * e.both_age / quantum))
    total = sum(weight.values())
    names = [n for n in field.constructs if n not in zero_points and n not in FOUNDATION]
    landed = sum(1 for n in names if field.constructs[n].layer.name == "APPARENT")
    i_am = field.dominant_state("I::Am").name if "I::Am" in field.constructs else None
    return {
        "open": len(open_progress),
        "in_flight": round(sum(open_progress), 4),
        "progress": round(sum(open_progress) / len(open_progress), 4) if open_progress else 0.0,
        "landed": round(landed / len(names), 4) if names else 0.0,
        "held": {st: round(weight[st] / total, 4) if total > 0 else 0.0 for st in STATES},
        "i_am": i_am,
    }


def field_topology(
    field: "ConcordancyField",
    cycle: int | None = None,
    zero_points: AbstractSet[str] | None = None,
    genealogy: "Genealogy | None" = None,
) -> Metrics:
    """Compute read-only topology metrics of the field.

    Does not modify field.constructs or field.edges. No networkx: pure Python,
    for Mac compatibility. Every tie is broken by sorted(), so the result is the
    same in every process.

    Args:
        field: the ConcordancyField (read-only access to constructs and edges)
        cycle: optional cycle number for trace annotation
        zero_points: set of Zero Point names (use S.ZERO_POINTS.keys())
        genealogy: optional Genealogy kept up to date every cycle; adds the
            genealogical depth of the constructs by layer

    Returns:
        A dict of scalar metrics: components, cycles, reciprocity, clustering,
        degree, the edges by state and by layer pair, the BOTH edges, the
        conflict depth, the genealogy if given, the breath if `cycle` is given,
        and the uncertainty of the instant.
    """
    zero_points = zero_points or set()
    edges = field.edges
    n_edges = len(edges)
    all_nodes = set(field.constructs)
    nodes = all_nodes - zero_points  # Zero Points stay out of the components and the clustering

    # Degrees (all edges, including to/from ZPs); the highest, and between equals
    # the last name in order (deterministic)
    out_deg: defaultdict[str, int] = defaultdict(int)
    in_deg: defaultdict[str, int] = defaultdict(int)
    for e in edges:
        out_deg[e.src] += 1
        in_deg[e.tgt] += 1
    total_deg = {n: in_deg.get(n, 0) + out_deg.get(n, 0) for n in nodes}
    max_deg_node, max_deg = max(total_deg.items(), key=lambda x: (x[1], x[0]), default=("", 0))

    undirected = _undirected(field, nodes)
    wccs = _weak_components(nodes, undirected)
    # The largest; between equals, the one whose first name comes last (deterministic)
    largest_wcc: set[str] = max(wccs, key=lambda c: (len(c), min(c))) if wccs else set()
    # Strongly connected components with more than one node: directed cycles (recursion loops)
    multi_scc = [c for c in _tarjan_iterative(nodes, _directed(field)) if len(c) > 1]
    triangle_count, clustering = _triangles_and_clustering(nodes, undirected)

    state_counts: defaultdict[str, int] = defaultdict(int)
    layer_pairs: defaultdict[str, int] = defaultdict(int)
    for e in edges:
        state_counts[e.state.name] += 1
        src, tgt = field.constructs.get(e.src), field.constructs.get(e.tgt)
        layer_pairs[f"{src.layer.name}->{tgt.layer.name}" if src and tgt else "UNKNOWN"] += 1

    both_total = sum(1 for e in edges if e.state.name == "BOTH")
    both_in_largest = sum(
        1 for e in edges if e.state.name == "BOTH" and e.src in largest_wcc and e.tgt in largest_wcc
    )
    conflict_hist = _conflict_depths(field, nodes)

    result: Metrics = {
        "constructs": len(all_nodes),
        "edges": n_edges,
        "nodes_excluding_zp": len(nodes),
        "zero_points": len(zero_points & all_nodes),  # isolated by definition
        "weak_components": len(wccs),
        "largest_wcc_share": round(len(largest_wcc) / max(len(nodes), 1), 4) if nodes else 0.0,
        "wcc_sizes_top5": sorted((len(c) for c in wccs), reverse=True)[:5],
        "strong_cycles": len(multi_scc),
        "largest_scc_size": max(len(c) for c in multi_scc) if multi_scc else 0,
        "reciprocity": _reciprocity(field),
        "triangles": triangle_count,
        "clustering": clustering,
        "max_degree": max_deg,
        "max_degree_node": max_deg_node[:60],
        "max_degree_share": round(max_deg / max(2 * n_edges, 1), 4),
        "edge_states": dict(state_counts),
        "layer_pairs": dict(layer_pairs),
        "both_total": both_total,
        "both_in_largest_wcc": both_in_largest,
        # the share of the BOTH edges that live in the largest component
        "both_largest_share": round(both_in_largest / max(both_total, 1), 4),
        "conflict_constructs": sum(conflict_hist.values()),
        "conflict_depth": {str(d): conflict_hist[d] for d in sorted(conflict_hist)},
    }
    if genealogy is not None:
        result["genealogy"] = genealogy.summary(field, nodes)
    if cycle is not None:  # breath, contraction and tolerance, read from the field
        result["cycle"] = cycle
        result["breath"] = field.breaths
        result["contraction"] = round(field.contraction, 3)
        result["tolerance"] = round(field.tolerance, 3)
    result["instant"] = uncertainty_of_the_instant(field, zero_points)
    return result


def _directed(field: "ConcordancyField") -> Graph:
    """Return each construct's successors, over every edge."""
    adj: defaultdict[str, set[str]] = defaultdict(set)
    for e in field.edges:
        adj[e.src].add(e.tgt)
    return adj


def _undirected(field: "ConcordancyField", nodes: AbstractSet[str]) -> Graph:
    """Return each of `nodes`' neighbours, either way along an edge (Zero Points can be neighbours)."""
    undirected: defaultdict[str, set[str]] = defaultdict(set)
    for e in field.edges:
        if e.src in nodes:
            undirected[e.src].add(e.tgt)
        if e.tgt in nodes:
            undirected[e.tgt].add(e.src)
    return undirected


def _weak_components(nodes: AbstractSet[str], undirected: Graph) -> list[set[str]]:
    """Return the weakly connected components among `nodes`, in a deterministic order."""
    visited: set[str] = set()
    components: list[set[str]] = []
    for start in sorted(nodes):
        if start in visited:
            continue
        comp: set[str] = set()
        stack = [start]
        while stack:
            n = stack.pop()
            if n in comp:
                continue
            comp.add(n)
            stack.extend(nb for nb in sorted(undirected[n]) if nb not in comp and nb in nodes)
        visited |= comp
        components.append(comp)
    return components


def _reciprocity(field: "ConcordancyField") -> float:
    """Return the share of the edges whose reverse edge is also in the field."""
    sources: defaultdict[str, set[str]] = defaultdict(set)  # who points at each construct
    for e in field.edges:
        sources[e.tgt].add(e.src)
    reciprocal = sum(1 for e in field.edges if e.tgt in sources.get(e.src, ()))
    return round(reciprocal / max(len(field.edges), 1), 4)


def _triangles_and_clustering(nodes: AbstractSet[str], undirected: Graph) -> tuple[int, float]:
    """Return the triangles among `nodes` and their mean clustering coefficient (undirected).

    A node with fewer than two neighbours has no coefficient and is left out of the mean.
    """
    triangles, clustering_sum, counted = 0, 0.0, 0
    for v in sorted(nodes):
        neighbors = undirected[v] & nodes
        k = len(neighbors)
        if k < 2:  # noqa: PLR2004 — a coefficient needs a pair of neighbours
            continue
        counted += 1
        tri_v = sum(1 for a, b in combinations(sorted(neighbors), 2) if b in undirected[a])
        triangles += tri_v
        clustering_sum += (2 * tri_v) / (k * (k - 1))  # each pair once, undirected
    # each triangle is counted once at each of its three vertices
    return triangles // 3, round(clustering_sum / counted, 4) if counted else 0.0


def _conflict_depths(field: "ConcordancyField", nodes: Iterable[str]) -> defaultdict[int, int]:
    """Return how many conflict constructs reach each conflict depth.

    A construct's depth is the deepest concordancy_depth among its edges.
    """
    edge_depth: defaultdict[str, int] = defaultdict(int)
    for e in field.edges:
        edge_depth[e.src] = max(edge_depth[e.src], e.concordancy_depth)
        edge_depth[e.tgt] = max(edge_depth[e.tgt], e.concordancy_depth)
    histogram: defaultdict[int, int] = defaultdict(int)
    for n in sorted(nodes):
        if field.constructs[n].conflict:
            histogram[edge_depth[n]] += 1
    return histogram


class Genealogy:
    """Genealogical depth of the field's constructs, read-only.

    Depth 0 is anything the field did not produce by [::]: percepts, anchors,
    approaches to the Sombunal. The product z of x::y (a concordancy or a conflict) has depth
    1 + max(depth(x), depth(y)).

    The parent -> product edges are pruned as they weaken, so depth cannot be
    read from the edges at sampling time. Call update() after every cycle: it
    reads that cycle's operations from ConcordancyOperator.ops_log, which
    records x, y and z for each one, and keeps depths only for the constructs
    still in the field (a name that concludes and returns later starts afresh).
    """

    def __init__(self) -> None:
        """Start with no depth known: everything is at depth 0 until [::] produces it."""
        self.depth: dict[str, int] = {}

    def update(self, concordancy: "ConcordancyOperator", cycle: int, field: "ConcordancyField") -> None:
        """Add the products of `cycle`, in execution order, from the session's ConcordancyOperator."""
        for op in concordancy.ops_log:  # read only
            if op.get("cycle") != cycle:
                continue
            x, y, z = op.get("x") or "", op.get("y") or "", op.get("z")
            if z:
                self.depth[z] = 1 + max(self.depth.get(x, 0), self.depth.get(y, 0))
        live = field.constructs
        self.depth = {n: d for n, d in self.depth.items() if n in live}

    def summary(self, field: "ConcordancyField", nodes: Iterable[str]) -> Metrics:
        """Summarize the depth over `nodes`.

        Returns:
            by_layer: for each layer, n, mean and max depth, and the same over the
            products alone (percepts, anchors and approaches left out); histogram:
            the constructs at each depth.
        """
        by_layer: defaultdict[str, list[int]] = defaultdict(list)
        hist: defaultdict[int, int] = defaultdict(int)
        for n in sorted(nodes):
            d = self.depth.get(n, 0)
            by_layer[field.constructs[n].layer.name].append(d)
            hist[d] += 1
        layers: Metrics = {}
        for layer in sorted(by_layer):
            ds = by_layer[layer]
            produced = [d for d in ds if d > 0]
            layers[layer] = {
                "n": len(ds),
                "mean": round(sum(ds) / len(ds), 3),
                "max": max(ds),
                "products": len(produced),
                "mean_products": round(sum(produced) / len(produced), 3) if produced else 0.0,
            }
        return {"by_layer": layers, "histogram": {str(d): hist[d] for d in sorted(hist)}}


def _tarjan_iterative(nodes: AbstractSet[str], adj: Graph) -> list[set[str]]:
    """Find the strongly connected components among `nodes`: Tarjan's algorithm, without recursion.

    An explicit stack of (node, its successors still to visit) replaces the
    recursion, so a long chain of constructs cannot overflow Python's stack.
    Nodes and successors are taken in sorted order: the same result in every process.

    Returns:
        The components, each a set of names.
    """
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    components: list[set[str]] = []

    def enter(v: str) -> tuple[str, Iterable[str]]:
        index[v] = low[v] = len(index)
        stack.append(v)
        on_stack.add(v)
        return v, iter(sorted(adj.get(v, ())))

    for root in sorted(nodes):
        if root in index:
            continue
        frames = [enter(root)]
        while frames:
            v, successors = frames[-1]
            child = next((w for w in successors if w in nodes and _visit(w, v, index, low, on_stack)), None)
            if child is not None:
                frames.append(enter(child))
                continue
            frames.pop()
            if frames:  # back in the parent: it reaches what its child reaches
                parent = frames[-1][0]
                low[parent] = min(low[parent], low[v])
            if low[v] == index[v]:  # v roots a component: pop it
                comp: set[str] = set()
                while True:
                    w = stack.pop()
                    on_stack.discard(w)
                    comp.add(w)
                    if w == v:
                        break
                components.append(comp)
    return components


def _visit(w: str, v: str, index: dict[str, int], low: dict[str, int], on_stack: set[str]) -> bool:
    """Return whether `v`'s successor `w` is new, to be entered; one on the stack lowers v's link."""
    if w not in index:
        return True
    if w in on_stack:
        low[v] = min(low[v], index[w])
    return False
