import math
import random
import matplotlib.pyplot as plt

random.seed(42)

def generate_customer_data():
    # Generate 3 realistic customer segments: (Annual Income $k, Spending Score 1-100)
    segment_centers = [
        (28, 78),   # Segment A: Budget-conscious high spenders
        (55, 50),   # Segment B: Mid-income balanced shoppers
        (88, 22),   # Segment C: High-income conservative savers
    ]
    customers = []
    for cx, cy in segment_centers:
        for _ in range(30):
            income = round(random.gauss(cx, 6.5), 1)
            score = round(min(100, max(1, random.gauss(cy, 7.0))), 1)
            customers.append((income, score))
    random.shuffle(customers)
    return customers

def euclidean_distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

def kmeans_cluster(points, k=3, max_iters=50):
    # Initialize K centroids from distinct random data points
    centroids = random.sample(points, k)

    for iteration in range(1, max_iters + 1):
        clusters = [[] for _ in range(k)]

        # Assignment step: map each customer to its nearest centroid
        for pt in points:
            distances = [euclidean_distance(pt, c) for c in centroids]
            nearest_idx = distances.index(min(distances))
            clusters[nearest_idx].append(pt)

        # Update step: recompute each centroid as the mean of its assigned points
        new_centroids = []
        for idx, cluster in enumerate(clusters):
            if cluster:
                mean_x = sum(p[0] for p in cluster) / len(cluster)
                mean_y = sum(p[1] for p in cluster) / len(cluster)
                new_centroids.append((round(mean_x, 2), round(mean_y, 2)))
            else:
                new_centroids.append(centroids[idx])

        # Stop early once centroids stabilize
        if new_centroids == centroids:
            print(f"[CONVERGED] Centroids stabilized at iteration {iteration}\n")
            break
        centroids = new_centroids

    return centroids, clusters

def plot_clusters(centroids, clusters, output_img="customer_clusters.png"):
    colors = ["#2563eb", "#16a34a", "#ea580c"]
    labels = ["Cluster 1", "Cluster 2", "Cluster 3"]

    plt.figure(figsize=(8, 5.5))
    for i, cluster in enumerate(clusters):
        xs = [p[0] for p in cluster]
        ys = [p[1] for p in cluster]
        plt.scatter(xs, ys, c=colors[i], label=f"{labels[i]} (n={len(cluster)})", alpha=0.75, s=45)

    cx = [c[0] for c in centroids]
    cy = [c[1] for c in centroids]
    plt.scatter(cx, cy, c="#111827", marker="X", s=200, linewidths=1.5, edgecolors="white", label="Final Centroids")

    plt.title("K-Means Customer Segmentation (Pure Python ML)", fontsize=13, fontweight="bold")
    plt.xlabel("Annual Income ($k)")
    plt.ylabel("Spending Score (1–100)")
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_img, dpi=150)
    print(f"[VISUALIZATION] Saved cluster chart -> {output_img}")

data = generate_customer_data()
final_centroids, final_clusters = kmeans_cluster(data, k=3)

print(f"{'Cluster':<10} {'Size':>6} {'Centroid (Income, Score)':>28}")
print("-" * 46)
for idx, (c, cl) in enumerate(zip(final_centroids, final_clusters), start=1):
    print(f"Cluster {idx:<2} {len(cl):>6} {f'(${c[0]:.1f}k, {c[1]:.1f})':>28}")

plot_clusters(final_centroids, final_clusters)