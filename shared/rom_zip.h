/* A zipped ROM read as if it were the ROM.
 *
 * rom_zip_unwrap() looks at a file already in memory. If it is a ZIP with a SNES ROM
 * inside (.sfc .smc .fig .swc, in any folder), the buffer is replaced by that ROM.
 * Among several ROMs the right one is found by its checksum: ROM_ZIP_CRC, the CRC-32 of
 * the game's ROM without a copier's 512 bytes in front, set by the build. Anything else
 * stays untouched, so the caller's own check explains the problem. Nothing is written to
 * disk. Sizes and the CRC-32 of the ZIP are checked. No other library is needed.
 *
 * Part of Quintet Enhanced Recomp. PolyForm Noncommercial 1.0.0, but for the unpacking itself:
 *
 * rom_zip_take, rom_zip_codes, rom_zip_symbol and rom_zip_inflate follow puff.c from zlib by Mark Adler closely.
 * This is an altered version, not the original. They stay under the zlib licence:
 *   Copyright (C) 2002-2013 Mark Adler
 *   This software is provided 'as-is', without any express or implied warranty. In no event will the author be held
 *   liable for any damages arising from the use of this software.
 *   Permission is granted to anyone to use this software for any purpose, including commercial applications, and to
 *   alter it and redistribute it freely, subject to the following restrictions:
 *   1. The origin of this software must not be misrepresented; you must not claim that you wrote the original
 *      software. If you use this software in a product, an acknowledgment in the product documentation would be
 *      appreciated but is not required.
 *   2. Altered source versions must be plainly marked as such, and must not be misrepresented as being the original
 *      software.
 *   3. This notice may not be removed or altered from any source distribution. */
#ifndef ROM_ZIP_H
#define ROM_ZIP_H
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define ROM_ZIP_MAX (16u * 1024u * 1024u)
#ifndef ROM_ZIP_CRC
#define ROM_ZIP_CRC 0u          /* not known: a ZIP with several ROMs is not opened */
#endif

typedef struct { const uint8_t *in; size_t n, at; uint32_t bits; int have, bad; } RomZipBits;
typedef struct { uint16_t count[16], sym[288]; } RomZipCodes;

static inline uint32_t rom_zip_le(const uint8_t *p, int n) {
  uint32_t v = 0;
  for (int i = 0; i < n; ++i) v |= (uint32_t)p[i] << (8 * i);
  return v;
}
static inline uint32_t rom_zip_take(RomZipBits *b, int n) {
  while (b->have < n) {
    if (b->at >= b->n) { b->bad = 1; return 0; }
    b->bits |= (uint32_t)b->in[b->at++] << b->have;
    b->have += 8;
  }
  const uint32_t v = b->bits & ((1u << n) - 1u);
  b->bits >>= n;
  b->have -= n;
  return v;
}
/* Returns 0 for a usable set of code lengths. */
static inline int rom_zip_codes(RomZipCodes *c, const uint8_t *len, int n) {
  uint16_t at[16];
  int left = 1;
  memset(c->count, 0, sizeof(c->count));
  for (int i = 0; i < n; ++i) c->count[len[i]]++;
  c->count[0] = 0;
  for (int i = 1; i < 16; ++i) {
    left = left * 2 - c->count[i];
    if (left < 0) return 1;
  }
  at[1] = 0;
  for (int i = 1; i < 15; ++i) at[i + 1] = (uint16_t)(at[i] + c->count[i]);
  for (int i = 0; i < n; ++i)
    if (len[i]) c->sym[at[len[i]]++] = (uint16_t)i;
  return 0;
}
static inline int rom_zip_symbol(RomZipBits *b, const RomZipCodes *c) {
  int code = 0, first = 0, index = 0;
  for (int l = 1; l < 16; ++l) {
    code |= (int)rom_zip_take(b, 1);
    if (b->bad) return -1;
    const int count = c->count[l];
    if (code - count < first) return c->sym[index + (code - first)];
    index += count;
    first = (first + count) << 1;
    code <<= 1;
  }
  return -1;
}
/* Raw DEFLATE; 1 when exactly `out_n` bytes came out. */
static inline int rom_zip_inflate(const uint8_t *in, size_t n, uint8_t *out, size_t out_n) {
  static const uint16_t lbase[29] = {3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258};
  static const uint8_t lext[29] = {0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0};
  static const uint16_t dbase[30] = {1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577};
  static const uint8_t dext[30] = {0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13};
  static const uint8_t order[19] = {16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15};
  RomZipBits b = {in, n, 0, 0, 0, 0};
  RomZipCodes lc, dc;
  size_t o = 0;
  int last;
  do {
    last = (int)rom_zip_take(&b, 1);
    const uint32_t type = rom_zip_take(&b, 2);
    if (b.bad || type == 3) return 0;
    if (type == 0) {
      b.bits = 0;
      b.have = 0;
      if (n - b.at < 4) return 0;
      const uint32_t len = rom_zip_le(in + b.at, 2);
      if ((len ^ rom_zip_le(in + b.at + 2, 2)) != 0xFFFFu) return 0;
      b.at += 4;
      if (len > n - b.at || len > out_n - o) return 0;
      memcpy(out + o, in + b.at, len);
      b.at += len;
      o += len;
      continue;
    }
    uint8_t len[320];
    int nl = 288, nd = 30;
    if (type == 1) {
      for (int i = 0; i < 288; ++i) len[i] = i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8;
      memset(len + 288, 5, 30);
    } else {
      nl = (int)rom_zip_take(&b, 5) + 257;
      nd = (int)rom_zip_take(&b, 5) + 1;
      const int nc = (int)rom_zip_take(&b, 4) + 4;
      if (b.bad || nl > 286 || nd > 30) return 0;
      memset(len, 0, sizeof(len));
      for (int i = 0; i < nc; ++i) len[order[i]] = (uint8_t)rom_zip_take(&b, 3);
      if (b.bad || rom_zip_codes(&lc, len, 19)) return 0;
      for (int i = 0; i < nl + nd;) {
        int s = rom_zip_symbol(&b, &lc), rep, v = 0;
        if (s < 0) return 0;
        if (s < 16) { len[i++] = (uint8_t)s; continue; }
        if (s == 16) {
          if (!i) return 0;
          v = len[i - 1];
          rep = 3 + (int)rom_zip_take(&b, 2);
        } else {
          rep = s == 17 ? 3 + (int)rom_zip_take(&b, 3) : 11 + (int)rom_zip_take(&b, 7);
        }
        if (b.bad || i + rep > nl + nd) return 0;
        while (rep--) len[i++] = (uint8_t)v;
      }
    }
    if (rom_zip_codes(&lc, len, nl) || rom_zip_codes(&dc, len + nl, nd)) return 0;
    for (;;) {
      int s = rom_zip_symbol(&b, &lc);
      if (s < 0) return 0;
      if (s < 256) {
        if (o >= out_n) return 0;
        out[o++] = (uint8_t)s;
        continue;
      }
      if (s == 256) break;
      if ((s -= 257) >= 29) return 0;
      const size_t l = lbase[s] + rom_zip_take(&b, lext[s]);
      s = rom_zip_symbol(&b, &dc);
      if (s < 0 || s >= 30) return 0;
      const size_t d = dbase[s] + rom_zip_take(&b, dext[s]);
      if (b.bad || d > o || l > out_n - o) return 0;
      for (size_t i = 0; i < l; ++i, ++o) out[o] = out[o - d];
    }
  } while (!last);
  return o == out_n;
}
static inline int rom_zip_is_rom_name(const uint8_t *name, size_t n) {
  char e[4];
  if (n < 5 || name[n - 4] != '.') return 0;
  if (n >= 9 && !memcmp(name, "__MACOSX/", 9)) return 0;
  for (int i = 0; i < 3; ++i) {
    e[i] = (char)name[n - 3 + i];
    if (e[i] >= 'A' && e[i] <= 'Z') e[i] = (char)(e[i] + 32);
  }
  return !memcmp(e, "sfc", 3) || !memcmp(e, "smc", 3) || !memcmp(e, "fig", 3) || !memcmp(e, "swc", 3);
}
static inline uint32_t rom_zip_crc(const uint8_t *p, size_t n) {
  uint32_t c = 0xFFFFFFFFu;
  for (size_t i = 0; i < n; ++i) {
    c ^= p[i];
    for (int k = 0; k < 8; ++k) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
  }
  return c ^ 0xFFFFFFFFu;
}
/* The file whose entry in the ZIP's list is at `hit`, unpacked and checked; else NULL. */
static inline uint8_t *rom_zip_file(const uint8_t *z, size_t n, size_t hit, size_t *out_n) {
  const uint32_t flags = rom_zip_le(z + hit + 8, 2), method = rom_zip_le(z + hit + 10, 2);
  const size_t packed = rom_zip_le(z + hit + 20, 4), size = rom_zip_le(z + hit + 24, 4);
  const size_t local = rom_zip_le(z + hit + 42, 4);
  if ((flags & 1) || !size || size > ROM_ZIP_MAX) return NULL;
  if (local > n || n - local < 30 || rom_zip_le(z + local, 4) != 0x04034B50u) return NULL;
  const size_t data = local + 30 + rom_zip_le(z + local + 26, 2) + rom_zip_le(z + local + 28, 2);
  if (data > n || packed > n - data) return NULL;
  uint8_t *rom = (uint8_t *)malloc(size + 1);
  if (!rom) return NULL;
  int ok = 0;
  if (method == 0 && packed == size) { memcpy(rom, z + data, size); ok = 1; }
  else if (method == 8) ok = rom_zip_inflate(z + data, packed, rom, size);
  if (!ok || rom_zip_crc(rom, size) != rom_zip_le(z + hit + 16, 4)) { free(rom); return NULL; }
  rom[size] = 0;
  *out_n = size;
  return rom;
}
/* The ROM inside, in a new malloc'ed buffer with a zero byte after it; else NULL. */
static inline uint8_t *rom_zip_extract(const uint8_t *z, size_t n, size_t *out_n) {
  size_t e, hit = 0;
  int found = 0, tries = 0;
  if (n < 22 || rom_zip_le(z, 4) != 0x04034B50u) return NULL;
  for (e = n - 22;; --e) {
    if (rom_zip_le(z + e, 4) == 0x06054B50u) break;
    if (!e || n - e > 22u + 65535u) return NULL;
  }
  const uint32_t entries = rom_zip_le(z + e + 10, 2);
  /* first look: is the list sound, is there only one ROM, or one with the right checksum? Second look, for
   * several: a copier's 512 bytes in front hide the checksum, so those are unpacked and looked at. */
  for (int look = 0; look < 2; ++look) {
    size_t at = rom_zip_le(z + e + 16, 4);
    for (uint32_t i = 0; i < entries; ++i) {
      if (at > n || n - at < 46 || rom_zip_le(z + at, 4) != 0x02014B50u) return NULL;
      const size_t name = rom_zip_le(z + at + 28, 2);
      const size_t next = 46 + name + rom_zip_le(z + at + 30, 2) + rom_zip_le(z + at + 32, 2);
      if (next > n - at) return NULL;
      if (rom_zip_is_rom_name(z + at + 46, name)) {
        if (!look) {
          ++found;
          if (found == 1 || (ROM_ZIP_CRC && rom_zip_le(z + at + 16, 4) == ROM_ZIP_CRC)) hit = at;
        } else if (rom_zip_le(z + at + 24, 4) % 1024u == 512u && ++tries <= 64) {      /* a made-up list may promise thousands */
          size_t got = 0;
          uint8_t *rom = rom_zip_file(z, n, at, &got);
          if (rom && rom_zip_crc(rom + 512, got - 512) == ROM_ZIP_CRC) { *out_n = got; return rom; }
          free(rom);
        }
      }
      at += next;
    }
    if (!look) {
      if (!found) return NULL;
      if (found == 1 || (ROM_ZIP_CRC && rom_zip_le(z + hit + 16, 4) == ROM_ZIP_CRC)) return rom_zip_file(z, n, hit, out_n);
      if (!ROM_ZIP_CRC) return NULL;
    }
  }
  return NULL;
}
static inline int rom_zip_unwrap(uint8_t **data, size_t *size) {
  size_t n = 0;
  uint8_t *rom = data && *data ? rom_zip_extract(*data, *size, &n) : NULL;
  if (!rom) return 0;
  free(*data);
  *data = rom;
  *size = n;
  return 1;
}
#endif /* ROM_ZIP_H */
