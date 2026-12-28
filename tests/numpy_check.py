import time; t=time.time()
import numpy as np
print("numpy", np.__version__, "imported in %.1f s"%(time.time()-t), flush=True)
def ck(n,f):
    try: r=f(); print("ok  " if r is True else "BAD ", n, "" if r is True else r, flush=True)
    except BaseException as e: print("ERR ", n, repr(e)[:200], flush=True)
a=np.arange(12.).reshape(3,4)
ck("sum/mean", lambda: bool(a.sum()==66 and a.mean()==5.5))
ck("matmul", lambda: (a@a.T).tolist()==[[14.,38.,62.],[38.,126.,214.],[62.,214.,366.]])
for t_ in "f4 f8 i1 i2 i4 i8 u1 u2 u4 u8 c8 c16 f2".split():
    ck("dot "+t_, lambda: bool(np.dot(np.arange(1,5,dtype=t_),np.arange(1,5,dtype=t_))==30))
ck("unique (C++ table)", lambda: np.unique(np.array([3,1,3,2,1])).tolist()==[1,2,3])
ck("unique str", lambda: np.unique(np.array(["b","a","b"])).tolist()==["a","b"])
ck("sort", lambda: np.sort(np.array([3.,1.,2.])).tolist()==[1,2,3])
ck("fft", lambda: bool(np.allclose(np.fft.ifft(np.fft.fft(a[0])),a[0])))
m=np.array([[4.,1.],[2.,3.]])
ck("solve", lambda: bool(np.allclose(m@np.linalg.solve(m,[1.,2.]),[1,2])))
ck("eig", lambda: bool(np.allclose(sorted(np.linalg.eig(m)[0]),[2,5])))
ck("svd", lambda: bool(np.allclose(np.linalg.svd(m)[1],[5.1166727,1.9543951])))
def sing():
    try: np.linalg.inv(np.zeros((2,2)))
    except np.linalg.LinAlgError: return True
ck("singular matrix raises", sing)
ck("random", lambda: [round(float(x),6) for x in np.random.default_rng(42).random(3)]==[0.773956,0.438878,0.858598])
ck("mt19937", lambda: [round(float(x),6) for x in np.random.RandomState(42).rand(3)]==[0.374540,0.950714,0.731994])
ck("byte orders", lambda: np.array([1,2],dtype="<i4").astype(">i4").tobytes()==b"\0\0\0\1\0\0\0\2")
ck("nan/inf", lambda: bool(np.isnan(np.float64("nan")) and np.isinf(np.array([1.])/0)[0]))
ck("parse/print", lambda: repr(np.array([0.1,1e-300,1/3]))=="array([1.00000000e-001, 1.00000000e-300, 3.33333333e-001])")
def sv():
    np.save("/tmp/x.npy",a); return bool((np.load("/tmp/x.npy")==a).all())
ck("save/load", sv)
for d in ("f4","f8"):
    x=np.ones(1000000,d); s=time.time(); [x+x for _ in range(5)]; e=time.time()-s; print("add 1M",d,"%.0f million/s"%(5/e))
import warnings; warnings.simplefilter("always")
def w(n,f):
    with warnings.catch_warnings(record=True) as l:
        warnings.simplefilter("always")
        try: r=f()
        except Exception as e: r=repr(e)
    print("%-10s"%n, str(r).replace("\n"," ")[:60], [str(x.message)[:45] for x in l], flush=True)
one=np.array([1.]); 
w("divide",lambda: one/0)
w("invalid",lambda: np.sqrt(-one))
w("0/0",lambda: (one*0)/0)
w("overflow",lambda: np.array([1e308])*10)
w("under",lambda: np.errstate(under="warn").__enter__() or np.array([1e-308])*1e-10)
w("exp",lambda: np.exp(np.array([1000.])))
w("f4",lambda: np.array([1e38],"f4")*np.float32(100))
w("cast",lambda: np.array([np.nan]).astype("i4"))
w("inv",lambda: np.linalg.inv(np.zeros((2,2))))
w("chol",lambda: np.linalg.cholesky(np.array([[-1.,0],[0,1]])))
