#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <math.h>
typedef struct { PyObject_HEAD double x; } Pt;
static PyObject *Pt_len(PyObject *s, PyObject *a){ return PyFloat_FromDouble(sqrt(((Pt*)s)->x)); }
static int Pt_init(PyObject *s, PyObject *a, PyObject *k){ return PyArg_ParseTuple(a,"d",&((Pt*)s)->x)?0:-1; }
static PyMethodDef Pt_m[]={{"root",Pt_len,METH_NOARGS,0},{0}};
static PyTypeObject Pt_Type={PyVarObject_HEAD_INIT(&PyType_Type,0) .tp_name="spam.Pt",.tp_basicsize=sizeof(Pt),.tp_flags=Py_TPFLAGS_DEFAULT|Py_TPFLAGS_BASETYPE,.tp_methods=Pt_m,.tp_init=Pt_init,.tp_new=PyType_GenericNew};
static PyObject *fail(PyObject *s, PyObject *a){ errno=ENOENT; return PyErr_SetFromErrno(PyExc_OSError); }
static PyObject *say(PyObject *s, PyObject *a){ printf("from C: %s\n", "stdio is shared"); fflush(stdout); Py_RETURN_NONE; }
static PyMethodDef M[]={{"fail",fail,METH_NOARGS,0},{"say",say,METH_NOARGS,0},{0}};
static struct PyModuleDef D={PyModuleDef_HEAD_INIT,"spam",0,-1,M};
PyMODINIT_FUNC PyInit_spam(void){ if(PyType_Ready(&Pt_Type)<0) return NULL; PyObject *m=PyModule_Create(&D); PyModule_AddObjectRef(m,"Pt",(PyObject*)&Pt_Type); return m; }
