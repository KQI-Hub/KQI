companded=[-382]
l = -382
for _ in range(16):
    l+=7
    companded.append(l)
for _ in range(16):
    l+=6
    companded.append(l)
for _ in range(16):
    l+=4
    companded.append(l)
for _ in range(31):
    l+=2
    companded.append(l)
for _ in range(48):
    l+=1
    companded.append(l)
companded.append(1) # 128
l=1
for _ in range(48):
    l+=1
    companded.append(l)
for _ in range(31):
    l+=2
    companded.append(l)
for _ in range(16):
    l+=4
    companded.append(l)
for _ in range(16):
    l+=6
    companded.append(l)
for _ in range(16):
    l+=7
    companded.append(l)
companded[255]=383

print(companded)
print(companded[127])
