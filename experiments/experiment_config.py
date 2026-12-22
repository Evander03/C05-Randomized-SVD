# Target rank
K = 10

# Randomized SVD parameters
OVERSAMPLING = 5
L = K + OVERSAMPLING

# Power iteration counts
POWER_ITERATIONS = [0, 1, 2, 3, 5]

# Singular value spectrum types
SPECTRUM_TYPES = [
    "fast",
    "slow",
    "gap"
]

# Matrix dimensions (m, n)
MATRIX_SHAPES = [
    (200, 100),
    (500, 300),
    (1000, 800)
]

# Number of repeated experiments
NUM_REPEATS = 3

# Random seed
RANDOM_SEED = 42
