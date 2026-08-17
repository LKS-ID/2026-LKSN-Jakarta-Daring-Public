from z3 import *

seed = 0x16801
target = [0x96095741886a3ffb,0x508a956f0183c3c4,0x6f1ba7f2700407a7,0x94d8f08c3a79cdc6,0xce2c3c65b97a53cb]

def rol(x, r):
    return RotateLeft(x, r & 7)


def ror(x, r):
    return RotateRight(x, r & 7)


def next_key(state):
    state = (state * 1103515245 + 12345) & 0xffffffff
    key = 1000 + ((state >> 16) % 9000)
    return state, key


a = [BitVec(f"a{i}", 8) for i in range(40)]
s = Solver()

for x in a:
    s.add(UGE(x, 0x20))
    s.add(ULE(x, 0x7e))

for i, c in enumerate(b"LKS{"):
    s.add(a[i] == c)
s.add(a[-1] == ord("}"))

t = []
state = seed
for b in range(5):
    state, key = next_key(state)
    for j in range(8):
        i = b * 8 + j
        r1 = (key + j) & 7
        r2 = ((key >> 3) + j) & 7
        y = rol(a[i] ^ BitVecVal(key & 0xff, 8), r1)
        y = y ^ BitVecVal((key >> 8) & 0xff, 8)
        y = ror(y, r2)
        t.append(y)

for b, w in enumerate(target):
    for j in range(8):
        s.add(t[b * 8 + j] == ((w >> (8 * j)) & 0xff))

if s.check() != sat:
    print("???")

m = s.model()
print("".join(chr(m[a[i]].as_long()) for i in range(40)))