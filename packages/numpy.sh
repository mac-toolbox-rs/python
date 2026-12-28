# Plain C loops; no BLAS (NumPy has its own LAPACK in C).
SETUP="-Ddisable-optimization=true -Ddisable-highway=true -Ddisable-intel-sort=true -Ddisable-svml=true -Dblas=none -Dlapack=none -Dallow-noblas=true"
