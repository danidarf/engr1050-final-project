# Component 4: run the trained jacket model on the Pico (no WiFi needed)
import math
import jacket_model


class JacketModelClass:
    # Same network as the notebook, written without torch so it runs on the Pico
    def __init__(self, W1, b1, W2, b2):
        self.W1 = W1
        self.b1 = b1
        self.W2 = W2
        self.b2 = b2

    def forward(self, x):
        h1 = []
        for i in range(len(self.W1)):
            z = self.b1[i]
            for j in range(len(x)):
                z += self.W1[i][j] * x[j]
            h1.append(math.tanh(z))
        y = self.b2[0]
        for i in range(len(h1)):
            y += self.W2[0][i] * h1[i]
        return 1 / (1 + math.exp(-y))


anyJacketModel = JacketModelClass(*jacket_model.ANY_JACKET)
heavyJacketModel = JacketModelClass(*jacket_model.HEAVY_JACKET)
JACKETS = ["NONE", "LIGHT", "HEAVY"]

# [temperature F, humidity %, wind mph, clouds %]
tests = [[80, 50, 5, 20], [60, 60, 5, 50], [60, 60, 25, 90],
         [52, 60, 3, 50], [52, 60, 20, 80], [30, 50, 10, 50]]

for weather in tests:
    x = [(weather[i] - jacket_model.MEAN[i]) / jacket_model.STD[i] for i in range(4)]
    p_any = anyJacketModel.forward(x)
    p_heavy = heavyJacketModel.forward(x)
    choice = 2 if p_heavy > 0.5 else (1 if p_any > 0.5 else 0)
    print(f"{weather[0]}F, {weather[2]}mph wind -> P(any) {p_any:.2f}, P(heavy) {p_heavy:.2f} -> {JACKETS[choice]}")
