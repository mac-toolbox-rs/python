/* product.h: what "Install Python 3.15" installs beside MacBash. The program itself is MacBash's installer (brush-classic-mac/installer),
   whose own product.h says what a product may define. */
#include "../app/version.h"
#define PRODUCT PYTHON
#define FILES "Python Files"
#define PRODUCT_APP PYTHON
#define PRODUCT_CREATOR 'bPyt'
#define PRODUCT_CREATOR_TEXT "bPyt"
/* The first page has room for three lines, with four steps. The Python Software Foundation asks that a changed Python says so. */
#define PRODUCT_ABOUT "Python is a programming language that is easy to begin with. This is " PYTHON " for Mac OS 9, with its library, pip, and packages to choose from. This is an unofficial, modified version of Python, not made or endorsed by the Python Software Foundation."
#define PRODUCT_WHAT "Python needs MacBash, a Unix shell with its utilities, which is always installed with it."
#define PRODUCT_NEW "This installs an unofficial, modified " PYTHON ", not made or endorsed by the Python Software Foundation, the packages that you choose, and MacBash, the Unix shell and utilities that it needs."
#define PRODUCT_UPDATE "This program updates " PYTHON " and adds packages. Your files and settings stay. It is an unofficial, modified version, not made or endorsed by the Python Software Foundation."
#define PRODUCT_KEEPS "This installs an unofficial, modified " PYTHON ", not made or endorsed by the Python Software Foundation, and the packages that you choose. The MacBash on this Mac has the Unix shell and utilities that it needs."
#define PRODUCT_STEPS {"Select a place for the Unix folder", "Choose packages for Python", "Choose Unix utilities, if you want more", "Choose your user name"}
#define PRODUCT_READY PYTHON " is ready. It is in the Applications folder, with Terminal."
#define PRODUCT_DONE "Open " PYTHON " in the Applications folder, and type at its prompt >>>. File > Run File starts a program: there are examples in your home folder. Terminal has the shell, with python3 and pip."
#define PRODUCT_PROMPT ">>>"
#define PACKAGES_WORD "Packages:"
#define PACKAGES_TITLE "Choose Packages"
#define PACKAGES_ASK "Check the packages for Python that you want, then click Continue."
#define PACKAGES_ONE "a package"
#define PACKAGES_HELP "Python itself, with its library and pip, is always installed. You can open this installer again to add a package. What is installed already stays when it is not checked, but is not updated. pip gets packages in pure Python from the Internet."
