"""
KMI - KQI Model For images
---
Reference Implementation of the KQ Image codec.
"""
VER = "0.0.0"

from datetime import datetime, timezone # for KQI timestamping
from math import sqrt

import mcv
from ycocg import rgb_to_ycocg_r, ycocg_r_to_rgb
from haar import haar_on_plane, unhaar_plane
from chunking import bitmap_to_chunkmap, chunkmap_to_bitmap, flat_bitmap_to_chunkmap
from huffman import huffman_enc, huffman_dec
from scqoi2 import compress, decompress
from ppmgen import get_alpha, gal_pack

def sparse_check(plane: list, sparse_val: int, flat: bool = True):
    if flat:
        for px in plane:
            if px != sparse_val:
                return False
    else:
        for r in plane:
            for px in r:
                if px != sparse_val:
                    return False
    return True

def kqi_haar_plane(channel, img_w, img_h, q, chw, sbw, fourlevels: bool = False):
    out_w = [None, 1+(q*chw*sbw[4]), 1+(q*chw*sbw[5]), 1+(q*chw*sbw[6])]
    in_w = [1+(q*chw*sbw[0]), 1+(q*chw*sbw[1]), 1+(q*chw*sbw[2]), 1+(q*chw*sbw[3])]

    img_hw, img_hh = (img_w+1)//2, (img_h+1)//2
    if fourlevels:
        ininin_w = [1+(q*chw*sbw[0]), 1+(q*chw*sbw[1]), 1+(q*chw*sbw[2]), 1+(q*chw*sbw[3])]
        inin_w = [None, 1+(q*chw*sbw[4]), 1+(q*chw*sbw[5]), 1+(q*chw*sbw[6])]
        in_w = [None, 1+(q*chw*sbw[7]), 1+(q*chw*sbw[8]), 1+(q*chw*sbw[9])]
        out_w = [None, 1+(q*chw*sbw[10]), 1+(q*chw*sbw[11]), 1+(q*chw*sbw[12])]

        img_qw, img_qh = (img_hw+1)//2, (img_hh+1)//2
        img_ew, img_eh = (img_qw+1)//2, (img_qh+1)//2

    chunked_image = bitmap_to_chunkmap(channel)
    s, h, v, d = haar_on_plane(chunked_image, img_w, img_h, out_w)
    chunked_s = flat_bitmap_to_chunkmap(s, img_hw, img_hh)
    ss, sh, sv, sd = haar_on_plane(chunked_s, img_hw, img_hh, in_w)

    if fourlevels:
        chunked_ss = flat_bitmap_to_chunkmap(ss, img_qw, img_qh)
        sss, ssh, ssv, ssd = haar_on_plane(chunked_ss, img_qw, img_qh, inin_w)
        chunked_sss = flat_bitmap_to_chunkmap(sss, img_ew, img_eh)
        ssss, sssh, sssv, sssd = haar_on_plane(chunked_sss, img_ew, img_eh, ininin_w)
        return ssss, sssh, sssv, sssd, ssh, ssv, ssd, sh, sv, sd, h, v, d
    else:
        return ss, sh, sv, sd, h, v, d

def flatten(lst):
    out = []
    for item in lst:
        out.extend(item)
    return out

def make_chunk(ctype: str, cdata: bytes):
    if len(ctype) != 2:
        raise ValueError("Chunk Type must be exactly 2!")
    return ctype.encode('ascii')+len(cdata).to_bytes(6, 'little')+cdata

def make_text_chunk(ctype: str, cdata: str):
    if len(ctype) != 1:
        raise ValueError("Chunk Type must be exactly 1!")
    chk = bytearray(f't{ctype}'.encode('ascii'))

    cdata = cdata.encode('utf-8') # processes the cdata

    chk.extend(len(cdata).to_bytes(6, 'little'))
    chk.extend(cdata)
    return chk

def make_subband_chunk(ctype: str, plane: bytes, subband: int, effort: int):
    if len(ctype) != 1:
        raise ValueError("Chunk Type must be exactly 1!")
    chk = bytearray(f's{ctype}'.encode('ascii'))

    cdata = bytearray([subband]) # 0 is sum-sum, 1 is sum-hdiff, 2 is sum-vdiff, 3 is sum-diag, 4 is hdiff, 5 is vdiff, and 6 is diag
    scq2plane = compress(plane, effort) # scQOI2 compression
    huffcoded = huffman_enc(scq2plane) # Huffman coding
    cdata.extend(huffcoded)

    chk.extend(len(cdata).to_bytes(6, 'little'))
    chk.extend(cdata)
    return chk

def make_alpha_chunk(ctype: str, plane: bytes, effort: int):
    if len(ctype) != 1:
        raise ValueError("Chunk Type must be exactly 1!")
    chk = bytearray(f'a{ctype}'.encode('ascii'))

    plane = bytes(flatten(plane))

    scq2plane = compress(plane, effort) # scQOI2 compression
    cdata = huffman_enc(scq2plane) # Huffman coding

    chk.extend(len(cdata).to_bytes(6, 'little'))
    chk.extend(cdata)
    return chk

def encode(src_img, quality: int = 80, *, alpha = True, subsample: bool = False, metadata: bool = True, comments: list = None, enc_params: str = "", description: str = None, license = None, diff_coeff = None, icc: bytes = None, effort: int = 2, alpha_quality: int = 8, checksum: bool = False, verbose: bool = False, profile: int = 0):
    assert quality>=1 and quality<=100, "Image quality out of range"
    assert alpha_quality>0 and alpha_quality<9, "Alpha quality out of range"
    assert effort>=0, "Effort cannot be under 0"
    assert profile>=0, "Profile cannot be under 0"
    assert profile<=2, "Unknown/Unsupported Profile"

    bits = bytearray(b'kqif') # kqif header bytes 0-3
    # get dimensions
    img_w = len(src_img[0])
    img_h = len(src_img)
    img_hw, img_hh = (img_w+1)//2, (img_h+1)//2
    if subsample:
        cimg_w, cimg_h = img_hw, img_hh
        cimg_hw, cimg_hh = (img_hw+1)//2, (img_hh+1)//2
    else:
        cimg_w, cimg_h, cimg_hw, cimg_hh = img_w, img_h, img_hw, img_hh

    bits.extend(img_w.to_bytes(4, 'little')) # width, bytes 4-7
    bits.extend(img_h.to_bytes(4, 'little')) # height, bytes 8-11

    grayscale = False
    if type(src_img[0][0]) == int:
        grayscale = True
        if alpha is True:
            alpha = False

    img_a = None
    if alpha is True:
        img_a = get_alpha(src_img)
        if type(img_a) is list and sparse_check(img_a, 255, False):
            img_a = None
            alpha = False # disable alpha if it has no purpose
    elif type(alpha) is list:
        img_a = alpha
    if not img_a:
        alpha = False # disable alpha if it doesnt exist

    if alpha and alpha_quality < 8:
        if verbose:
            print('Degrading alpha quality')
        alph_div = 2**(9-alpha_quality)
        for y in range(len(img_a)):
            for x in range(len(img_a[0])):
                img_a[y][x] = min(round(img_a[y][x]/alph_div)*alph_div, 255)

    channels = 3
    if alpha:
         channels +=1
    if grayscale:
         channels -=2
    bits.append(channels) # channels count, byte 12

    bits.append(bool(icc)*2) # colorspace, 0=sRGB+lA; 1=lRGBA; 2=ICC Chunk, byte 13
    bits.append(int(subsample)) # subsampling mode, 0=4:4:4, 1=4:2:0; byte 14
    bits.append(profile) # profile setting byte, byte 15

    if verbose:
        print('Encoded kqif header')

    if icc:
        bits.extend(make_chunk("cS", icc)) # embed ICC profile
    if metadata:
        bits.extend(make_text_chunk("C", datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")))
        bits.extend(make_text_chunk("E", mcv.save({"name":"kmi","version":VER,"build_date":"","params":enc_params,"input_fn":"","output_fn":""}, comment="file generated by KQI Model for Images (KMI)"))) # add encoder info
    if license: # add license info
        if type(license) is str: # assume MCV formatted input
            bits.extend(make_text_chunk("L", license))
        elif type(license) is list: # construct from list
            bits.extend(make_text_chunk("L", mcv.save({"license":license[0],"name":license[1],"author":license[2],"year":license[3]})))
    if description:
        bits.extend(make_text_chunk("D", description)) # add description
    for comment in comments:
        bits.extend(make_text_chunk("X", comment)) # add comments

    if verbose:
        print('Encoded KQI metadata')

    # lossy companded YCoCg-R, it is good for colors with low saturation
    if grayscale:
        img_y = src_img
    else:
        img_y, img_co, img_cg = rgb_to_ycocg_r(src_img, subsample=subsample)

    if diff_coeff is None:
        qual_div = (sqrt(100 / quality)*10)-9 # adjust curve to be more.. sane
        qd_coeff = qual_div-1
    else:
        qd_coeff = diff_coeff # set difference coefficient directly.

    if verbose:
        print(f'Difference Coefficient: {qd_coeff}')

    y_w = 1.5
    co_w = 1.8
    cg_w = 1.9
    if profile == 0:
        subband_w = [0.4, 0.85, 0.85, 1.35, 1.9, 1.9, 2.2]
    else: # SSSS, SSSH/SSSV, SSSD, SSH/SSV, SSD, SH/SV, SD, H/V, D
        subband_w = [0.25, 0.35, 0.35, 0.45, 0.85, 0.85, 1.35, 1.9, 1.9, 2.2, 2.5, 2.5, 2.8]

    if verbose:
        print('Encoding KQI pixel data')

    # transform to haar stuffs
    # yss, ysh, ysv, ysd, yh, yv, yd

    fourlevels = bool(profile == 1)

    y_sb = kqi_haar_plane(img_y, img_w, img_h, qd_coeff, y_w, subband_w, fourlevels)
    if not grayscale:
        # coss, cosh, cosv, cosd, coh, cov, cod
        co_sb = kqi_haar_plane(img_co, cimg_w, cimg_h, qd_coeff, co_w, subband_w, fourlevels)
        # cgss, cgsh, cgsv, cgsd, cgh, cgv, cgd
        cg_sb = kqi_haar_plane(img_cg, cimg_w, cimg_h, qd_coeff, cg_w, subband_w, fourlevels)

    if alpha:
        bits.extend(make_alpha_chunk("L", img_a, effort))

    if grayscale:
        for sbt, sby in enumerate(y_sb):
            sp = sparse_check(sby, 0) if sbt == 0 else sparse_check(sby, 127)
            if not sp:
                bits.extend(make_subband_chunk("Y", sby, sbt, effort))
    else:
        for sbt, (sby, sbco, sbcg) in enumerate(zip(y_sb, co_sb, cg_sb)):
            spy = sparse_check(sby, 0) if sbt == 0 else sparse_check(sby, 127)
            if not spy:
                bits.extend(make_subband_chunk("Y", sby, sbt, effort))

            spco = sparse_check(sbco, 128) if sbt == 0 else sparse_check(sbco, 127)
            if not spco:
                bits.extend(make_subband_chunk("O", sbco, sbt, effort))

            spcg = sparse_check(sbcg, 128) if sbt == 0 else sparse_check(sbcg, 127)
            if not spcg:
                bits.extend(make_subband_chunk("G", sbcg, sbt, effort))

    bits.extend(b'eF') # EoF Marker
    if verbose:
        print('Added EoF marker')

    if checksum:
        if verbose:
            print('Calculating checksums')
        head = bits[:16]
        body = bits[16:]
        chunk_layout, chunk_len, chunk_data = kqi_to_chunks(bits)

        bkup = bytearray()
        for cht, chl in zip(chunk_layout, chunk_len):
            bkup.extend(cht)
            bkup.extend(chl)

        cb = make_chunk('cB', bkup)

        crcs = bytearray(kqi_sum32(bkup))
        for dat in chunk_data:
            crc = kqi_sum32(dat)
            crcs.extend(crc)

        cr = make_chunk('cR', crcs)
        rbits = head
        rbits.extend(cr)
        rbits.extend(cb)
        rbits.extend(body)
        return rbits

    return bits

def kqi_sum32(data: bytes):
    csum = 0
    for b in data:
        csum+=(b+1)
    return int(csum%4294967296).to_bytes(4, 'little')

def decode_plane(sb, sizes, sbl, chroma=False): # Claude wrote this loop because my dumb ass made a bunch of repeated calls and its messy
    cur = unhaar_plane(sb[0], sb[1], sb[2], sb[3], sbl, chroma)
    for i, (w, h) in enumerate(sizes):
        cur = chunkmap_to_bitmap(cur, w, h)
        if i == len(sizes) - 1:
            return cur
        k = 4 + 3 * i
        cur = unhaar_plane(flatten(cur), sb[k], sb[k + 1], sb[k + 2], None, chroma)

def kqi_to_chunks(kqi_bytes: bytes, verbose: bool = False):
    bw = 16 # start at the start of the 1st chunk
    chunk_layout = []
    chunk_len = []
    chunk_data = []
    while True:
        TwoCC = kqi_bytes[bw:bw+2]
        if TwoCC == b'eF':
            break
        chk_len = kqi_bytes[bw+2:bw+8]
        chk_len_i = int.from_bytes(chk_len, "little")

        chunk_layout.append(TwoCC)
        chunk_len.append(chk_len)
        chunk_data.append(kqi_bytes[bw+8:bw+8+chk_len_i])

        bw+=chk_len_i+8
    return chunk_layout, chunk_len, chunk_data

def decode(kqi_bytes: bytes, *, verbose = False, recover = False):
    if kqi_bytes[0:4] != b'kqif':
        raise ValueError("Not a KQI Image!")
    img_w = int.from_bytes(kqi_bytes[4:8], "little")
    img_h = int.from_bytes(kqi_bytes[8:12], "little")
    channels = kqi_bytes[12]
    colorspace = kqi_bytes[13]
    is_subsampled = bool(kqi_bytes[14])
    profile = kqi_bytes[15]
    iscolor = channels > 2

    img_hw, img_hh = (img_w+1)//2, (img_h+1)//2
    img_qw, img_qh = (img_hw+1)//2, (img_hh+1)//2
    img_ew, img_eh = (img_qw+1)//2, (img_qh+1)//2

    if profile == 0:
        img_sbl = ((img_hw+1)//2)*((img_hh+1)//2)
    elif profile == 1:
        img_sbl = ((img_ew+1)//2)*((img_eh+1)//2)

    if profile == 0:
        y_sb, co_sb, cg_sb = [None]*7, [None]*7, [None]*7
    elif profile == 1:
        y_sb, co_sb, cg_sb = [None]*13, [None]*13, [None]*13
    alph = None

    if is_subsampled:
        cimg_w, cimg_h = img_hw, img_hh
        cimg_hw, cimg_hh = img_qw, img_qh
        cimg_qw, cimg_qh = img_ew, img_eh
        cimg_ew, cimg_eh = (img_ew+1)//2, (img_eh+1)//2
        if profile == 0:
            cimg_sbl = ((cimg_hw+1)//2)*((cimg_hh+1)//2)
        elif profile == 1:
            cimg_sbl = ((cimg_ew+1)//2)*((cimg_eh+1)//2)
    else:
        cimg_w, cimg_h, cimg_hw, cimg_hh, cimg_qw, cimg_qh, cimg_ew, cimg_eh, cimg_sbl = img_w, img_h, img_hw, img_hh, img_qw, img_qh, img_ew, img_eh, img_sbl

    bw = 16 # start at the start of the 1st chunk
    while True:
        TwoCC = kqi_bytes[bw:bw+2]
        if TwoCC == b'eF':
            break
        if len(TwoCC) != 2:
            print ("An error occured in image decoding! Read past end of KQI file, eF marker missed! File may be severely corrupted!")
            break

        chk_len = int.from_bytes(kqi_bytes[bw+2:bw+8], "little")
        if TwoCC == b'sY':
            sbid = kqi_bytes[bw+8]
            if verbose:
                print('sY chunk found, subband:', sbid, 'length:', chk_len)
            try:
                y_sb[sbid] = decompress(huffman_dec(kqi_bytes[bw+9:bw+8+chk_len], recover), recover)
            except Exception as e:
                print(f'An error occured in image decoding! {e}\nExpect damaged/degraded output!')

        elif TwoCC == b'sO':
            sbid = kqi_bytes[bw+8]
            if verbose:
                print('sO chunk found, subband:', sbid, 'length:', chk_len)
            try:
                co_sb[sbid] = decompress(huffman_dec(kqi_bytes[bw+9:bw+8+chk_len], recover), recover)
            except Exception as e:
                print(f'An error occured in image decoding! {e}\nExpect damaged/degraded output!')

        elif TwoCC == b'sG':
            sbid = kqi_bytes[bw+8]
            if verbose:
                print('sG chunk found, subband:', sbid, 'length:', chk_len)
            try:
                cg_sb[sbid] = decompress(huffman_dec(kqi_bytes[bw+9:bw+8+chk_len], recover), recover)
            except Exception as e:
                print(f'An error occured in image decoding! {e}\nExpect damaged/degraded output!')

        elif TwoCC == b'aL' and channels%2 == 0:
            if verbose:
                print('aL chunk found, length:', chk_len)
            try:
                alph = decompress(huffman_dec(kqi_bytes[bw+8:bw+8+chk_len], recover), recover)
            except Exception as e:
                print(f'An error occured in image decoding! {e}\nExpect damaged/degraded output!')
        else:
            if verbose:
                print(TwoCC, chk_len) # simply print unknown chunk statistics
        bw+=chk_len+8

    if profile == 0:
        y_sizes  = [(img_hw, img_hh), (img_w, img_h)]
        c_sizes  = [(cimg_hw, cimg_hh), (cimg_w, cimg_h)]
    elif profile == 1:
        y_sizes  = [(img_ew, img_eh), (img_qw, img_qh), (img_hw, img_hh), (img_w, img_h)]
        c_sizes  = [(cimg_ew, cimg_eh), (cimg_qw, cimg_qh), (cimg_hw, cimg_hh), (cimg_w, cimg_h)]

    dimg_y = decode_plane(y_sb, y_sizes, img_sbl)

    if iscolor:
        dimg_co = decode_plane(co_sb, c_sizes, cimg_sbl, True)
        dimg_cg = decode_plane(cg_sb, c_sizes, cimg_sbl, True)

        return ycocg_r_to_rgb(dimg_y, dimg_co, dimg_cg, alph, subsampled=is_subsampled)
    elif channels == 2:
        return gal_pack(dimg_y, alph)
    else:
        return dimg_y

# encoding
#src_img = qoi_dec(open("sunset.qoi", "rb").read())
#kqi = encode(src_img, alpha=False, subsample=True)
#open("sunset_subsamp.kqi", "wb").write(kqi)

# decoding
#kqi = open("sunset_subsamp.kqi", "rb").read()
#dimg = decode(kqi)
#open("sunset_subsamp.pam", "wb").write(pam_from_list(dimg))
