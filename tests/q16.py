# with a music pack (silent dummy tracks for every song number): does the song change still get through?
from q15 import *
import struct
pcm=b'MSU1'+struct.pack('<I',0)+b'\0'*(44100*4)
F={f'msu1/sb_msu1-{n}.pcm':pcm for n in range(256)}
def one(j):
    out,d=go(j[0],j[1],seq(655),2400,files=F,env={'SNESRECOMP_MSU1':os.path.join(H,'runs','q15'+j[1],'app','msu1','sb_msu1')}); print(j[1],[l for l in out.splitlines() if 'MSU' in l][:12])
one((H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp','pack'))
