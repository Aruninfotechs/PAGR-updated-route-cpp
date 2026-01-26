import os

# Output directory
OUT_DIR = "benchmarks"
DESIGN = "demo"

# Small grid (safe for testing)
xSize = 6
ySize = 6
nLayers = 2

unit_wire_cost = 1.0
unit_via_cost = 2.0
of_weights = [1.0, 1.0]

capacity = 10
min_length = 1


def write_cap():
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"{DESIGN}.cap")

    with open(path, "w") as f:
        # Dimensions
        f.write(f"{nLayers} {xSize} {ySize}\n")

        # Costs
        f.write(
            f"{unit_wire_cost} {unit_via_cost} "
            + " ".join(str(w) for w in of_weights)
            + "\n"
        )

        # Horizontal edge lengths
        f.write(" ".join(["1"] * (xSize - 1)) + "\n")

        # Vertical edge lengths
        f.write(" ".join(["1"] * (ySize - 1)) + "\n")

        # Per-layer info + capacity matrices
        for layer in range(nLayers):
            direction = layer % 2  # 0 = H, 1 = V
            f.write(f"{layer} {direction} {min_length}\n")

            for _ in range(ySize):
                f.write(" ".join([str(capacity)] * xSize) + "\n")

    print(f"[OK] Wrote {path}")


def write_net():
    path = os.path.join(OUT_DIR, f"{DESIGN}.net")

    with open(path, "w") as f:
        f.write("Net0\n(\n")
        f.write("[(0, 1, 1)]\n")
        f.write("[(0, 4, 4)]\n")
        f.write(")\n")

    print(f"[OK] Wrote {path}")


if __name__ == "__main__":
    write_cap()
    write_net()
