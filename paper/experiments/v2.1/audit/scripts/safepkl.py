import os
import pickle,io
class R(pickle.Unpickler):
    def find_class(self,m,n): raise pickle.UnpicklingError(f'blocked {m}.{n}')
def load(p): return R(open(p,'rb')).load()
