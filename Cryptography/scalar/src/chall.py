from secrets import randbelow
from collections import namedtuple
from Crypto.Util.number import inverse

Point = namedtuple('Point', 'x y')
p = 0xE95E4A5F737059DC60DFC7AD95B3D8139515620F
a = 0x340E7BE2A280EB74E2BE61BADA745D97E8F7C300
b = 0x1E589A8595423412134FAA2DBDEC95C8D8675E58

assert 4 * (a ** 3) + 27 * (b ** 2) != 0
G = Point(0xBED5AF16EA3F6A4F62938C4631EB5AF7BDBCDBC3, 0x1667CB477A1A8EC338F94741669C976316DA6321)
k = randbelow(p)

def add(first, second):
    return ((first % p) + (second % p)) % p

def subtract(first, second):
    return (first % p - second % p + p) % p

def multiply(first, second):
    return ((first % p) * (second % p)) % p

def divide(first, second):
    return multiply(first, inverse(second, p))

def point_addition(P, Q):
    if (P.x == 0 and P.y == 0):
        return Q
    if (Q.x == 0 and Q.y == 0):
        return P
    
    x1, y1, x2, y2 = P.x, P.y, Q.x, Q.y
    
    if (x1 == x2 and (y1 + y2) % p == 0):
        return Point(0, 0)
    
    if (x1 != x2 or y1 != y2):
        res = divide(subtract(y2, y1), subtract(x2, x1))
    else:
        res = divide(add(multiply(3, multiply(x1, x1)), a), multiply(2, y1))
    
    x3 = subtract(subtract(multiply(res, res), x1), x2)
    y3 = subtract(multiply(res, subtract(x1, x3)), y1)
    return Point(x3, y3)

def scalar_multiplication(k, P):
    Q = Point(0, 0)
    k = bin(k)[2:]
    
    for k_i in k:
        Q = point_addition(Q, Q)
        if (k_i == '1'):
            Q = point_addition(Q, P)
        
    return Q

while True:
    x = int(input('x = '))
    y = int(input('y = '))
    Z = scalar_multiplication(k, Point(x, y))
    print(f'{Z.x = }')
    print(f'{Z.y = }')
    
    if input('continue? ').strip() != 'y':
        break

guess = int(input('guess = '))

if guess == k:
    print(open('flag.txt').read())