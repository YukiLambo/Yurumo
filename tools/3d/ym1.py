import json,base64,struct,numpy as np
def load(path):
    d=json.load(open(path));b=base64.b64decode(d['b'])
    assert b[:4]==b'YM1\0'
    nv,ni=struct.unpack_from('<II',b,4);mn=np.array(struct.unpack_from('<3f',b,12));mx=np.array(struct.unpack_from('<3f',b,24))
    o=36;q=np.frombuffer(b,np.uint16,nv*3,o).reshape(-1,3).astype(np.float64);o+=nv*6
    uv=np.frombuffer(b,np.uint16,nv*2,o).reshape(-1,2).astype(np.float64)/65535;o+=nv*4
    idx=np.frombuffer(b,np.uint16 if nv<65536 else np.uint32,ni,o).reshape(-1,3)
    pos=mn+q/65535*(mx-mn)
    return pos,uv,idx
