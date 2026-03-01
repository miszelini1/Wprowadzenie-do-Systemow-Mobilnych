import math
import matplotlib.pyplot as plot

a = 16807
b = 0
c = 2147483647
stan = 12345


def generator_losowych():
    global stan
    stan = (a * stan + b) % c
    return stan / c


def generuj_poisson(lam):
    X = -1
    s = 1.0
    q = math.exp(-lam)

    while s > q:
        u = generator_losowych()
        s = s * u
        X = X + 1
    return X


def generuj_normalny(mu, sigma):
    u1 = generator_losowych()
    u2 = generator_losowych()

    z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)

    return mu + sigma * z0


n = 5000
dane_poisson = []
dane_normalny = []

for i in range(n):
    dane_poisson.append(generuj_poisson(5))
    dane_normalny.append(generuj_normalny(10, 2))


plot.figure(1)
plot.title("Rozkład Poissona (lambda=5)")
plot.hist(dane_poisson, bins=15, edgecolor='black')
plot.xlabel("Wartość")
plot.ylabel("Ilość wystąpień")

plot.figure(2)
plot.title("Rozkład Normalny (mu=10, sigma=2)")
plot.hist(dane_normalny, bins=100, edgecolor='black', color='orange')
plot.xlabel("Wartość")
plot.ylabel("Ilość wystąpień")

plot.show()