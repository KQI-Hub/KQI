companded_table = [-255, -251, -247, -243, -239, -235, -231, -227, -223, -219, -215, -211, -207, -203, -199, -195, -191, -187, -183, -179, -175, -171, -167, -163, -159, -157, -155, -153, -151, -149, -147, -145, -143, -141, -139, -137, -135, -133, -131, -129, -127, -125, -123, -121, -119, -117, -115, -113, -111, -109, -107, -105, -103, -101, -99, -97, -95, -93, -91, -89, -87, -85, -83, -81, -79, -77, -75, -73, -71, -69, -67, -65, -63, -61, -59, -57, -55, -53, -51, -49, -48, -47, -46, -45, -44, -43, -42, -41, -40, -39, -38, -37, -36, -35, -34, -33, -32, -31, -30, -29, -28, -27, -26, -25, -24, -23, -22, -21, -20, -19, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68, 70, 72, 74, 76, 78, 80, 82, 84, 86, 88, 90, 92, 94, 96, 98, 100, 102, 104, 106, 108, 110, 112, 114, 116, 118, 120, 122, 124, 126, 128, 130, 132, 134, 136, 138, 140, 142, 144, 146, 148, 150, 152, 154, 156, 158, 162, 166, 170, 174, 178, 182, 186, 190, 194, 198, 202, 206, 210, 214, 218, 222, 226, 230, 234, 238, 242, 246, 250, 255]

def rgb_to_ycocg_r(img: list, subsample=False):
    y, co, cg = [], [], []
    co_tmp, cg_tmp = [], []
    for i, row in enumerate(img):
        y.append([])
        if subsample:
            co_tmp.append([])
            cg_tmp.append([])
        if not subsample:
            co.append([])
            cg.append([])
        for ii, px in enumerate(row):
            R, G, B = px[0], px[1], px[2]
            Co = R - B
            tmp = B + Co//2
            Cg = G - tmp
            Y = tmp + Cg//2

            Y = max(0, min(255, Y))
            Co = compand(Co)
            Cg = compand(Cg)

            y[-1].append(Y)
            if subsample:
                co_tmp[-1].append(Co)
                cg_tmp[-1].append(Cg)
            else:
                co[-1].append(Co)
                cg[-1].append(Cg)
    if subsample:
        h = len(y)
        w = len(y[0])
        ho = h%2
        wo = w%2
        for py in range(h):
            if not py%2:
                co.append([])
                cg.append([])
            for x in range(w):
                if not x%2 + py%2:
                    co_pot = [co_tmp[py][x]]
                    cg_pot = [cg_tmp[py][x]]
                    if not (wo and x == w-1):
                        co_pot.append(co_tmp[py][x+1])
                        cg_pot.append(cg_tmp[py][x+1])
                    if not (ho and py == h-1):
                        co_pot.append(co_tmp[py+1][x])
                        cg_pot.append(cg_tmp[py+1][x])
                    if not (ho and py == h-1) and not (wo and x == w-1):
                        co_pot.append(co_tmp[py+1][x+1])
                        cg_pot.append(cg_tmp[py+1][x+1])
                    co[-1].append(round((sum(co_pot))/len(co_pot)))
                    cg[-1].append(round((sum(cg_pot))/len(cg_pot)))
    return y, co, cg

def list_get(lst, index, default=None):
    return lst[index] if 0 <= index < len(lst) else default

def ycocg_r_to_rgb(y: list, co: list, cg: list, al: list = None, subsampled=False):
    img = []
    for rwi in range(len(y)):
        img.append([])
        for pxi in range(len(y[0])):
            Y = y[rwi][pxi]
            if subsampled:
                Co = companded_table[co[rwi//2][pxi//2]]
                Cg = companded_table[cg[rwi//2][pxi//2]]
            else:
                Co = companded_table[co[rwi][pxi]]
                Cg = companded_table[cg[rwi][pxi]]

            tmp = Y - Cg//2
            G = Cg + tmp
            B = tmp - Co//2
            R = B + Co

            R = max(0, min(255, R))
            G = max(0, min(255, G))
            B = max(0, min(255, B))

            if al:
                img[-1].append((R,G,B, list_get(al, (rwi*len(y[0])+pxi), 255)))
            else:
                img[-1].append((R,G,B))
    return img

def clamp(i, m, n):
    return min(max(i, m), n)

compand_lut = [
    min(range(256),key=lambda i: (abs(companded_table[i] - n), abs(companded_table[i])))
    for n in range(-255, 256)
]

def compand(n):
    return compand_lut[clamp(n + 255, 0, 510)]
