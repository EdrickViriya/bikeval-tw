"""Draw the end-to-end architecture diagram as a PNG."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(11, 5.2))
ax.set_xlim(0, 11)
ax.set_ylim(0, 5.2)
ax.axis("off")

GREEN = "#14532d"
LIGHT = "#e8f0ea"
GREY = "#6b7280"

def box(x, y, w, h, title, lines, fc=LIGHT, ec=GREEN):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                       linewidth=1.4, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w/2, y + h - 0.32, title, ha="center", va="top",
            fontsize=11, fontweight="bold", color=GREEN)
    ax.text(x + w/2, y + h - 0.72, "\n".join(lines), ha="center", va="top",
            fontsize=8.5, color="#1d2230")

def arrow(x1, y1, x2, y2):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14,
                        linewidth=1.4, color=GREY)
    ax.add_patch(a)

# stages, left to right
box(0.1, 1.6, 2.0, 2.0, "Sources",
    ["Ruten", "FB groups", "PTT BIKE", "Shopee", "Carousell"], fc="#fff")
box(2.5, 1.7, 1.9, 1.8, "Ingestion",
    ["scrapers /", "official APIs", "(rate limited,", "robots aware)"])
box(4.8, 1.7, 1.9, 1.8, "Raw store",
    ["object storage", "/ CSV-Parquet", "(append only)"])
box(7.1, 1.7, 1.9, 1.8, "Processing",
    ["spec parser", "+ price model", "(batch job)"])
box(9.4, 1.7, 1.5, 1.8, "Serving DB",
    ["SQLite /", "Postgres"])

# delivery sits below serving
box(7.1, 0.05, 3.8, 1.1, "Delivery",
    ["web app  ·  /api/estimate  ·  /api/deals  ·  deal alerts"], fc="#fff")

arrow(2.1, 2.6, 2.5, 2.6)
arrow(4.4, 2.6, 4.8, 2.6)
arrow(6.7, 2.6, 7.1, 2.6)
arrow(9.0, 2.6, 9.4, 2.6)
arrow(10.15, 1.7, 9.5, 1.15)   # serving -> delivery
arrow(8.0, 1.7, 8.0, 1.15)     # processing -> delivery (model output)

ax.text(5.5, 4.6, "BikeVal TW — end-to-end data flow", ha="center",
        fontsize=13, fontweight="bold", color="#1d2230")

plt.tight_layout()
plt.savefig("docs/architecture.png", dpi=160, bbox_inches="tight")
print("saved docs/architecture.png")
