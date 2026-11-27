"""Independent check of every number shown in the Eigenvalues & Eigenvectors video."""
import math
from fractions import Fraction as F

A = [[4, 1], [2, 3]]


def mul(M, v):
    return [M[0][0] * v[0] + M[0][1] * v[1], M[1][0] * v[0] + M[1][1] * v[1]]


# characteristic polynomial: (4-l)(3-l) - 2 = l^2 - 7l + 10 = (l-5)(l-2)
for lam in range(-10, 11):
    assert (4 - lam) * (3 - lam) - 2 == lam * lam - 7 * lam + 10 == (lam - 5) * (lam - 2)
print("det(A - λI) = λ² - 7λ + 10 = (λ - 5)(λ - 2)  ok")

# eigenpairs
assert mul(A, [1, 1]) == [5, 5] == [5 * 1, 5 * 1]
assert mul(A, [1, -2]) == [2, -4] == [2 * 1, 2 * -2]
print("A(1,1) = (5,5) = 5(1,1);  A(1,-2) = (2,-4) = 2(1,-2)  ok")
# A - 5I and A - 2I rows
assert [[4 - 5, 1], [2, 3 - 5]] == [[-1, 1], [2, -2]]
assert [[4 - 2, 1], [2, 3 - 2]] == [[2, 1], [2, 1]]
print("A - 5I = [[-1,1],[2,-2]],  A - 2I = [[2,1],[2,1]]  ok")
# off-eigen vector
assert mul(A, [1, 0]) == [4, 2]
print("A(1,0) = (4,2): not a multiple of (1,0)  ok")

# trace and determinant
assert 5 + 2 == 4 + 3 == 7
assert 5 * 2 == 4 * 3 - 1 * 2 == 10
print("trace 7 = 5 + 2,  det 10 = 5 · 2  ok")

# eigen-coordinates and powers
assert [2 * 1 + 1 * 1, 2 * 1 + 1 * -2] == [3, 0]
assert mul(A, [3, 0]) == [12, 6] == [2 * 5 * 1 + 1 * 2 * 1, 2 * 5 * 1 + 1 * 2 * -2]
print("(3,0) = 2(1,1) + (1,-2);  A(3,0) = 10(1,1) + 2(1,-2) = (12,6)  ok")
x = [3, 0]
expect = [(3, 0), (12, 6), (54, 42), (258, 234), (1266, 1218)]
angles = [0.0, 26.6, 37.9, 42.2, 43.9]
for n in range(5):
    assert tuple(x) == expect[n]
    assert tuple(x) == (2 * 5 ** n + 2 ** n, 2 * 5 ** n - 2 * 2 ** n)     # 2·5^n v1 + 2^n v2
    assert round(math.degrees(math.atan2(x[1], x[0])), 1) == angles[n]
    x = mul(A, x)
print("A^n x = 2·5^n (1,1) + 2^n (1,-2); angles 0, 26.6, 37.9, 42.2, 43.9 → 45  ok")

# rotation by 90 degrees
R = [[0, -1], [1, 0]]
for lam in range(-5, 6):
    assert (0 - lam) * (0 - lam) - (-1) * 1 == lam * lam + 1 > 0
print("det(R - λI) = λ² + 1 > 0 for every real λ: no real eigenvalues  ok")
print("ALL CHECKS PASSED")
