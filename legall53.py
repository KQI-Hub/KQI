def list_get(lst, index, default=None):
    return lst[index] if 0 <= index < len(lst) else default

def tf(sequence):
    lf = [None]*(len(sequence)//2)
    hf = [None]*(len(sequence)//2)

    for i in range(0, len(sequence), 2):
        v = list_get(sequence, i, 0)
        nv = list_get(sequence, i+2, v)

        iv = (v+nv)>>1

        hv = list_get(sequence, i+1, v)
        fce = hv-iv

        lf[i>>1] = v + ((list_get(hf, (i>>1)-1, fce) + fce+2) >> 2)
        hf[i>>1] = fce

    return lf, hf

def itf(lf, hf):
    sequence = [None]*(len(lf)*2)

    for i, lv in enumerate(lf):
        hv = list_get(hf, i-1, list_get(hf, i, 0))
        sequence[i*2] = lv - ((hv + list_get(hf, i, 0) + 2) >> 2)

    for i in range(0, len(sequence), 2):
        v = sequence[i]
        nv = list_get(sequence, i+2, v)

        iv = (v+nv)>>1

        sequence[i+1] = list_get(hf, i>>1, 0)+iv

    return sequence
