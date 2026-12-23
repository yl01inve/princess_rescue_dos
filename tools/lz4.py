"""lz4.py - minimal LZ4 block compressor + reference decompressor (for validation)."""


def compress(src):
    src = bytes(src)
    n = len(src)
    out = bytearray()
    ht = {}
    anchor = 0
    i = 0
    MINMATCH = 4
    while i < n - 6:
        h = src[i:i + 4]
        j = ht.get(h, -1)
        ht[h] = i
        if j >= 0 and (i - j) < 65536 and src[j:j + 4] == h:
            ml = 4
            maxml = n - 6 - i          # keep >=6 trailing literals
            while ml < maxml and src[j + ml] == src[i + ml]:
                ml += 1
            litlen = i - anchor
            mlen = ml - MINMATCH
            token = (15 << 4) if litlen >= 15 else (litlen << 4)
            token |= 15 if mlen >= 15 else mlen
            out.append(token)
            if litlen >= 15:
                l = litlen - 15
                while l >= 255:
                    out.append(255); l -= 255
                out.append(l)
            out.extend(src[anchor:i])
            off = i - j
            out.append(off & 0xFF)
            out.append((off >> 8) & 0xFF)
            if mlen >= 15:
                l = mlen - 15
                while l >= 255:
                    out.append(255); l -= 255
                out.append(l)
            i += ml
            anchor = i
        else:
            i += 1
    # trailing literals
    litlen = n - anchor
    token = (15 << 4) if litlen >= 15 else (litlen << 4)
    out.append(token)
    if litlen >= 15:
        l = litlen - 15
        while l >= 255:
            out.append(255); l -= 255
        out.append(l)
    out.extend(src[anchor:n])
    return bytes(out)


def decompress(data, out_len):
    data = bytes(data)
    out = bytearray()
    p = 0
    n = len(data)
    while p < n:
        token = data[p]; p += 1
        litlen = token >> 4
        if litlen == 15:
            while True:
                b = data[p]; p += 1
                litlen += b
                if b != 255:
                    break
        out += data[p:p + litlen]
        p += litlen
        if p >= n:
            break
        off = data[p] | (data[p + 1] << 8)
        p += 2
        mlen = token & 15
        if mlen == 15:
            while True:
                b = data[p]; p += 1
                mlen += b
                if b != 255:
                    break
        mlen += 4
        start = len(out) - off
        for k in range(mlen):
            out.append(out[start + k])
    assert len(out) == out_len, (len(out), out_len)
    return bytes(out)


if __name__ == "__main__":
    import numpy as np
    rng = np.random.RandomState(1)
    for t in range(20):
        a = bytes(rng.randint(0, 256, rng.randint(1, 4000)))
        assert decompress(compress(a), len(a)) == a
    # structured data
    a = bytes([i // 10 % 256 for i in range(60000)])
    c = compress(a)
    assert decompress(c, len(a)) == a
    print("lz4 roundtrip OK; 60000 ->", len(c))
