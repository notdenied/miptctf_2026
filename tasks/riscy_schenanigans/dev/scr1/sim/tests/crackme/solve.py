#!/usr/bin/env python3

def u32(x):
    return x & 0xFFFFFFFF

CONSTS = [0xdeadbeef, 0xcafebabe, 0x8badf00d, 0x12345678]

def mix(x):
    return u32((x << 2) ^ (x >> 2))

def feistel_round_inv(Lp, Rp):
    R = Lp
    L = u32(Rp ^ mix(u32(Lp))) & 0xFFFF
    return (L, R)

N = 8

def transform_inverse(words):
    for i in range(N):
        words[i] = u32(words[i] ^ CONSTS[(N - 1 - i) % 4])
    for i in range(N - 1, 0, -1):
        words[i] = u32(words[i] ^ words[i - 1])
    for i in range(N):
        L, R = words[i] >> 16, words[i] & 0xFFFF
        L, R = feistel_round_inv(L, R)
        L, R = feistel_round_inv(L, R)
        words[i] = (L << 16) | R
    for i in range(N):
        words[i] = u32(words[i] ^ CONSTS[i % 4])

def main():
    expected = [
        0xd301b563, 0xa2765350, 0x6ddf9ecc, 0xf18ba091,
        0x2fcfe658, 0x40c87e2d, 0x292e330f, 0x828cd02f,
    ]
    words = list(expected)
    transform_inverse(words)
    flag = b''.join(words[i].to_bytes(4, 'little') for i in range(N))
    print(flag.decode('ascii', errors='replace'))

if __name__ == '__main__':
    main()
