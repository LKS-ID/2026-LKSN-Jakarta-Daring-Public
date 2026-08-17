# adapted from https://gist.github.com/r98inver/15607feb69f09e511eca38aee6389c75
from pwn import *
from time import time


def get_invalid_point(p, a, known_factors = [], check_point = False):
    """
    Input: the prime p, the fixed curve parameter a, and the already know factors
        that we do not want to repeat. Optionally we can check how much does it take
        to solve the dlp for a point before returning it with check_point=True.
    Output: an invalid point Q, the parameter b defining its curve, and the factors
        of its order.
    """
    while True:
        b = randint(1, p)
        E_1 = EllipticCurve(GF(p), [a, b])
        order = E_1.order()
        factors = prime_factors(order)
        
        # Compute the best order we can get from a point
        good_factors = []
        for f in factors:
            if f.nbits() <= 40 and not f in known_factors:
                good_factors.append(f)

        cof = prod(good_factors)
        if cof.nbits() >= 50:
            print(f'Found curve')
            break
    
    # Now that we have a good curve, we need to find the point
    G = E_1.gen(0) * (order // cof)
    assert G.order() == cof

    if check_point:
        # Sanity check that we can actually solve the invalid dlp
        r = randint(1, cof)
        Q = G*r

        print(f'Solving dlog for {cof.nbits()} bits order')
        tic = time()
        dlog = G.discrete_log(Q)
        assert dlog == r, (r, dlog)
        print(f'Done in {round(time() - tic, 2)} s')

    return G, b, good_factors


p = 0xE95E4A5F737059DC60DFC7AD95B3D8139515620F
a = 0x340E7BE2A280EB74E2BE61BADA745D97E8F7C300
b_real = 0x1E589A8595423412134FAA2DBDEC95C8D8675E58

E = EllipticCurve(GF(p), [a, b_real])
order = E.order()

# ---- Phase 1: collect enough usable weak-curve points offline ----
known_factors = []
Gs = []
Bs = []
target_bits = order.nbits() + 10

while True:
    G, new_b, new_factors = get_invalid_point(p, a, known_factors)
    known_factors.extend(new_factors)
    Gs.append(G)
    Bs.append(new_b)

    total_bits = prod(known_factors).nbits()
    print(f'Got {total_bits} total bits (need {target_bits})')
    if total_bits >= target_bits:
        break


# ---- Phase 2: query the oracle for each G, solve local dlog, collect residues ----
#conn = process(['python3', 'chall.py'])
conn = remote('localhost', 9595)

orders = []
dlogs = []

for i in range(len(Gs)):
    conn.sendlineafter(b'x = ', str(int(Gs[i][0])).encode())
    conn.sendlineafter(b'y = ', str(int(Gs[i][1])).encode())

    zx = int(conn.recvuntil(b'\n')[len(b'Z.x = '):].strip())
    zy = int(conn.recvuntil(b'\n')[len(b'Z.y = '):].strip())

    orders.append(Gs[i].order())

    Z = EllipticCurve(GF(p), [a, Bs[i]])(zx, zy)
    dlog = Gs[i].discrete_log(Z)
    dlogs.append(dlog)

    conn.sendlineafter(b'continue? ', b'n' if (i == len(Gs) - 1) else b'y')


# ---- Phase 3: CRT + submit guess ----
k = crt(dlogs, orders)
print(f'[+] recovered k = {k}')

conn.recvuntil(b'guess = ')
conn.sendline(str(int(k)).encode())
conn.interactive()