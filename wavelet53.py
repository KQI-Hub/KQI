import ppmgen
import legall53

# quantization tables
ll_compand_table = [-158, -150, -142, -134, -126, -118, -110, -102, -94, -86, -78, -70, -62, -58, -54, -50, -46, -42, -38, -34, -30, -26, -22, -18, -14, -12, -10, -8, -6, -4, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 129, 131, 133, 135, 137, 139, 141, 143, 145, 147, 149, 151, 153, 155, 157, 159, 161, 163, 165, 167, 169, 171, 173, 175, 177, 179, 181, 183, 185, 187, 189, 191, 193, 195, 197, 199, 201, 203, 205, 207, 209, 211, 213, 215, 217, 219, 221, 223, 225, 227, 229, 231, 233, 235, 237, 239, 241, 243, 245, 247, 249, 251, 253, 255, 257, 259, 261, 263, 265, 267, 269, 271, 275, 279, 283, 287, 291, 295, 299, 303, 307, 311, 315, 319, 327, 335, 343, 351, 359, 367, 375, 383, 391, 399, 407, 415]
ll_lut = [
    min(
        range(256),
        key=lambda i: (abs(ll_compand_table[i] - n), i % 2)
    )
    for n in range(-158, 415)
]
def ll_compand(n):
    return ll_lut[clamp(n+158, 0, 572)]

hllh_compand_table = [-382, -375, -368, -361, -354, -347, -340, -333, -326, -319, -312, -305, -298, -291, -284, -277, -270, -264, -258, -252, -246, -240, -234, -228, -222, -216, -210, -204, -198, -192, -186, -180, -174, -170, -166, -162, -158, -154, -150, -146, -142, -138, -134, -130, -126, -122, -118, -114, -110, -108, -106, -104, -102, -100, -98, -96, -94, -92, -90, -88, -86, -84, -82, -80, -78, -76, -74, -72, -70, -68, -66, -64, -62, -60, -58, -56, -54, -52, -50, -48, -47, -46, -45, -44, -43, -42, -41, -40, -39, -38, -37, -36, -35, -34, -33, -32, -31, -30, -29, -28, -27, -26, -25, -24, -23, -22, -21, -20, -19, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 51, 53, 55, 57, 59, 61, 63, 65, 67, 69, 71, 73, 75, 77, 79, 81, 83, 85, 87, 89, 91, 93, 95, 97, 99, 101, 103, 105, 107, 109, 111, 115, 119, 123, 127, 131, 135, 139, 143, 147, 151, 155, 159, 163, 167, 171, 175, 181, 187, 193, 199, 205, 211, 217, 223, 229, 235, 241, 247, 253, 259, 265, 271, 278, 285, 292, 299, 306, 313, 320, 327, 334, 341, 348, 355, 362, 369, 376, 383]
hllh_lut = [
    min(range(256), key=lambda i: abs(hllh_compand_table[i] - n))
    for n in range(-382, 383)
]
def hllh_compand(n):
    return hllh_lut[clamp(n+382, 0, 764)]

hh_compand_table = [-510, -501, -491, -481, -471, -461, -451, -441, -431, -421, -411, -401, -391, -381, -371, -361, -351, -343, -335, -327, -319, -311, -303, -295, -287, -279, -271, -263, -255, -247, -239, -231, -223, -219, -215, -211, -207, -203, -199, -195, -191, -187, -183, -179, -175, -171, -167, -163, -159, -155, -151, -147, -143, -139, -135, -131, -127, -123, -119, -115, -111, -107, -103, -99, -95, -93, -91, -89, -87, -85, -83, -81, -79, -77, -75, -73, -71, -69, -67, -65, -63, -61, -59, -57, -55, -53, -51, -49, -47, -45, -43, -41, -39, -37, -35, -33, -31, -30, -29, -28, -27, -26, -25, -24, -23, -22, -21, -20, -19, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68, 70, 72, 74, 76, 78, 80, 82, 84, 86, 88, 90, 92, 94, 96, 100, 104, 108, 112, 116, 120, 124, 128, 132, 136, 140, 144, 148, 152, 156, 160, 164, 168, 172, 176, 180, 184, 188, 192, 196, 200, 204, 208, 212, 216, 220, 224, 232, 240, 248, 256, 264, 272, 280, 288, 296, 304, 312, 320, 328, 336, 344, 352, 362, 372, 382, 392, 402, 412, 422, 432, 442, 452, 462, 472, 482, 492, 502, 510]
hh_lut = [
    min(range(256), key=lambda i: abs(hh_compand_table[i] - n))
    for n in range(-510, 511)
]
def hh_compand(n):
    return hh_lut[clamp(n+510, 0, 1020)]

# not quantization tables
def transpose(m): # flop x and y
    if m is None:
        return
    return [list(col) for col in zip(*m)]

def clamp(i, m=0, n=255): # keep i in a range. defaults to uint8 range
    return min(max(i, m), n)

def lose_data(s, qw):
    if qw > abs(s):
        return 0
    return round(round((s)/qw)*qw)

# transform
def legall_53_img(img, qw = [None, None, None, None]):
    lf = []
    hf = []
    # compose the horizontal wavelet things
    for row in img:
        tm1, tm2 = legall53.tf(row)
        lf.append(tm1)
        hf.append(tm2)
    # get collums
    vlf = transpose(lf)
    vhf = transpose(hf)

    # transform collumns
    ll, lh, hl, hh = [], [], [], []
    for coll, colh in zip(vlf, vhf):
        tm5, tm6 = legall53.tf(coll)
        tm7, tm8 = legall53.tf(colh)

        if qw[0]:
            tm5 = [lose_data(s, qw[0]) for s in tm5]
        if qw[2]:
            tm6 = [lose_data(s, qw[2]) for s in tm6]
        if qw[1]:
            tm7 = [lose_data(s, qw[1]) for s in tm7]
        if qw[3]:
            tm8 = [lose_data(s, qw[3]) for s in tm8]

        ll.append(tm5)
        lh.append(tm6)
        hl.append(tm7)
        hh.append(tm8)
    return transpose(ll), transpose(lh), transpose(hl), transpose(hh)

def list_get(lst, index, default=None):
    return lst[index] if 0 <= index < len(lst) else default

# reverse transform
def unlegall_53_img(ll, lh, hl, hh):
    if lh is None:
        lh = [[]]
    if hl is None:
        hl = [[]]
    if hh is None:
        hh = [[]]

    fll, flh, fhl, fhh = transpose(ll), transpose(lh), transpose(hl), transpose(hh)
    lf, hf = [], []
    for i in range(len(fll)):
        coll, colh = list_get(fll, i, []), list_get(flh, i, [])
        lf.append(legall53.itf(coll, colh))
    for i in range(len(fll)):
        coll, colh = list_get(fhl, i, []), list_get(fhh, i, [])
        hf.append(legall53.itf(coll, colh))

    img = []
    flf, fhf = transpose(lf), transpose(hf)
    for i in range(len(flf)):
        lfc, hfc = list_get(flf, i, []), list_get(fhf, i, [])
        img.append(legall53.itf(lfc, hfc))

    return img

def le_quant(ll, lh, hl, hh):
    if ll:
        llc = [[ll_compand(v) for v in row] for row in ll]
    else:
        llc = None
    lhc = [[hllh_compand(v) for v in row] for row in lh]
    hlc = [[hllh_compand(v) for v in row] for row in hl]
    hhc = [[hh_compand(v) for v in row] for row in hh]
    return llc, lhc, hlc, hhc

def le_unquant(llc, lhc, hlc, hhc):
    if llc:
        ll = [[ll_compand_table[v] for v in row] for row in llc]
    else:
        ll = None

    if lhc:
        lh = [[hllh_compand_table[v] for v in row] for row in lhc]
    else:
        lh = None

    if hlc:
        hl = [[hllh_compand_table[v] for v in row] for row in hlc]
    else:
        hl = None

    if hhc:
        hh = [[hh_compand_table[v] for v in row] for row in hhc]
    else:
        hh = None
    return ll, lh, hl, hh
