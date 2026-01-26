# Python Alpha Global Routing: An Educational Global Routing Framework

## Abstract

This repository provides a **stabilized and runnable implementation of a Python-based global routing framework**, derived from the original work of Roman Solovyev (ZFTurbo). The project is inspired by academic research in VLSI physical design, particularly the **ISPD Global Routing benchmarks** and the paper *PAGR: Accelerating Global Routing for VLSI Design Flow*.

The primary goal of this repository is to offer a **reproducible, educational, and experimental platform** for studying global routing algorithms, Steiner Tree–based routing, and congestion-aware grid routing. The implementation is intentionally simplified and adapted to ensure robustness on small synthetic benchmarks while preserving the conceptual structure of academic global routers.

---

## 1. Introduction

Global routing is a critical stage in the VLSI physical design flow. Given a set of nets and routing resources modeled as a coarse grid (GCell grid), the objective is to determine routing paths that minimize wirelength and congestion while respecting capacity constraints.

This project implements a **Steiner Tree–based global routing approach**, where each net is routed independently on a 3D grid graph (x, y, metal layers). The routing problem is approximated using graph algorithms, enabling rapid prototyping and algorithmic exploration.

Unlike contest-grade routers, this implementation prioritizes:

* Algorithmic clarity
* Reproducibility
* Ease of experimentation

---

## 2. Project Structure

```
Python-Alpha-Global-Routing/
├── benchmarks/
│   ├── demo.cap          # Synthetic routing resource file
│   └── demo.net          # Synthetic netlist file
├── router_simple.py      # Main global routing implementation
├── utils.py              # Parsers and helper utilities
├── generate_demo_benchmark.py  # Synthetic benchmark generator
├── requirements.txt
└── README.md
```

---

## 3. Methodology

### 3.1 Routing Resource Model

The routing area is modeled as a **3D grid graph**:

* Dimensions: `(x, y, layer)`
* Nodes represent GCells
* Edges represent routing tracks and vias

Each edge is assigned a weight derived from:

* Base routing cost
* Local congestion (capacity usage)
* Via penalties

#### Figure 1: 3D GCell Grid Representation

```
Layer 2 (Metal 2)
+---+---+---+
|   |   |   |
+---+---+---+
|   |   |   |
+---+---+---+

   ||  Via connections

Layer 1 (Metal 1)
+---+---+---+
|   |   |   |
+---+---+---+
|   |   |   |
+---+---+---+
```

---

### 3.2 Net Bounding Box Reduction

For each net, routing is restricted to the **minimum bounding box** enclosing all terminals. This significantly reduces graph size and improves runtime.

#### Figure 2: Net Bounding Box Extraction

```
+-----------------------+
|       Routing Grid    |
|   +-------------+     |
|   |   Net BB    |     |
|   |   o     o   |     |
|   |             |     |
|   |   o         |     |
|   +-------------+     |
+-----------------------+
```

---

### 3.3 Steiner Tree Approximation

Routing for each net is formulated as a **Steiner Tree Problem (STP)** on a weighted graph. Since STP is NP-hard, this project uses the **Kou–Markowsky–Berman (KMB) approximation algorithm**, provided by NetworkX.

The Kou method was selected due to:

* Robust behavior on grid graphs
* Stability on small and synthetic benchmarks
* Widespread use in academic literature

---

### 3.4 Capacity Update and Congestion Modeling

After routing a net, the capacity matrix is updated locally within the net’s bounding box. Subsequent nets observe the reduced capacities, enabling basic congestion awareness.

#### Figure 3: Sequential Net Routing with Capacity Updates

```
Net 1  --->  Update capacities
Net 2  --->  Observe congestion
Net 3  --->  Route with penalties
```

---

## 4. Installation and Setup

### 4.1 Requirements

* Python 3.9 or later
* pip package manager

Required Python packages:

* numpy
* networkx
* tqdm

---

### 4.2 Installation Steps

```bash
git clone https://github.com/abdulazees1111s/Python-Alpha-Global-Routing.git
cd Python-Alpha-Global-Routing
```

Create a virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\\Scripts\\activate     # Windows
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 5. Benchmark Generation

To enable immediate experimentation, the repository includes a **synthetic benchmark generator**.

```bash
python generate_demo_benchmark.py
```

This generates:

* `benchmarks/demo.cap`
* `benchmarks/demo.net`

These files conform to the expected ISPD-style format but are intentionally small for fast execution.

---

## 6. Running the Router

Execute the global router using:

```bash
python router_simple.py -net benchmarks/demo.net -cap benchmarks/demo.cap -output demo_out.txt
```

The router processes nets sequentially, displaying a progress bar and writing the routing solution to `demo_out.txt`.

---

## 7. Output Format

The output file follows a structured net-based format:

```
NetName
(
x1 y1 z1 x2 y2 z2
x2 y2 z2 x3 y3 z3
)
```

Each line represents a routed segment between two GCells.

---

## 8. Limitations

* Directional routing constraints are relaxed for robustness
* Not optimized for very large industrial benchmarks
* Intended for **educational and experimental use only**

---

## 9. Relation to Prior Work

This project is conceptually aligned with:

* *PAGR: Accelerating Global Routing for VLSI Design Flow*
* ISPD Global Routing Contests (2007, 2008, 2024)

However, it is **not a contest submission** and does not claim performance parity with industrial routers.

---

## 10. Conclusion

This repository provides a practical and accessible framework for understanding global routing algorithms in VLSI design. By emphasizing clarity, stability, and reproducibility, it serves as a valuable platform for students, researchers, and practitioners interested in routing optimization and physical design automation.

---

## References

1. R. Solovyev, *Python Alpha Global Routing*, GitHub Repository
2. ISPD Global Routing Contest Benchmarks
3. PAGR: Accelerating Global Routing for VLSI Design Flow
