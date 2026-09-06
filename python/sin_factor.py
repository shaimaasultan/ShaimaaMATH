import math
target = 35837
for b in range(1, math.isqrt(target) + 1):
    fract = target / b
    if (math.sin(math.pi * fract)) == 0:
        print(f"{b} is a factor of {target}")