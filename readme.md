SHA-1:
def rotl(n, b):
    """Rotate left for 32-bit integers"""
    return ((n << b) | (n >> (32 - b))) & 0xFFFFFFFF

def sha1(data):
    # 1. Preprocessing
    # Convert to bytearray if needed
    if isinstance(data, str):
        data = bytearray(data, 'utf-8')
    else:
        data = bytearray(data)
    
    original_len = len(data) * 8
    data.append(0x80)
    # Pad until length % 64 == 56
    while (len(data) % 64) != 56:
        data.append(0x00)
    # Append original length (64-bit big-endian)
    data += original_len.to_bytes(8, 'big')
    
    # 2. Initialize Hash Values
    h0, h1, h2, h3, h4 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0
    
    # 3. Process Blocks
    for i in range(0, len(data), 64):
        block = data[i:i+64]
        
        # Break into 16 32-bit words
        w = [int.from_bytes(block[j:j+4], 'big') for j in range(0, 64, 4)]
        
        # Extend to 80 words
        for j in range(16, 80):
            w.append(rotl(w[j-3] ^ w[j-8] ^ w[j-14] ^ w[j-16], 1))
        
        # Initialize working variables
        a, b, c, d, e = h0, h1, h2, h3, h4
        
        # 80 Rounds
        for j in range(80):
            if 0 <= j <= 19:
                f = (b & c) | ((~b) & d)
                k = 0x5A827999
            elif 20 <= j <= 39:
                f = b ^ c ^ d
                k = 0x6ED9EBA1
            elif 40 <= j <= 59:
                f = (b & c) | (b & d) | (c & d)
                k = 0x8F1BBCDC
            else:
                f = b ^ c ^ d
                k = 0xCA62C1D6
            
            temp = (rotl(a, 5) + f + e + k + w[j]) & 0xFFFFFFFF
            e = d
            d = c
            c = rotl(b, 30)
            b = a
            a = temp
        
        # Add to hash
        h0 = (h0 + a) & 0xFFFFFFFF
        h1 = (h1 + b) & 0xFFFFFFFF
        h2 = (h2 + c) & 0xFFFFFFFF
        h3 = (h3 + d) & 0xFFFFFFFF
        h4 = (h4 + e) & 0xFFFFFFFF

    # 4. Final Digest
    return f"{h0:08x}{h1:08x}{h2:08x}{h3:08x}{h4:08x}"

# Test
print(sha1("abc")) 
# Expected: a9993e364706816aba3e25717850c26c9cd0d89d   