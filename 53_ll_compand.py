ll_lut = []
for n in range(-158, 415):
    ll_lut.append(round(((n + 158) / 573 ) * 255))

print(ll_lut)