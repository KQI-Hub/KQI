companded=[-158]
l = -158
# low-pass/negative range
for _ in range(12):
    l+=8
    companded.append(l)
for _ in range(12):
    l+=4
    companded.append(l)
for _ in range(6):
    l+=2
    companded.append(l)
for _ in range(2):
    l+=1
    companded.append(l)
# index 32 is 0, start of unquantized range
for _ in range(127):
    l+=1
    companded.append(l)
# index 159 is 127, start of half-precision range
for _ in range(64):
    l+=2
    companded.append(l)
# index 224 is the start of the high-pass/over-255 range
for _ in range(8):
    l+=2
    companded.append(l)
for _ in range(12):
    l+=4
    companded.append(l)
for _ in range(12):
    l+=8
    companded.append(l)
#companded[255]=415 we dont need this actually

print(companded)
print(len(companded))
print(companded[32])
print(companded[159])
print(companded[255])
