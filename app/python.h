/* python.h: the application Python: Terminal's windows (brush-classic-mac/terminal/app.h) with python3 in them. */
#include "version.h"
#define APP PYTHON
#define APP_CREATOR 'bPyt'
/* One Pascal string: 255 characters at most. */
#define APP_ABOUT PYTHON " for Mac OS 9: an unofficial, modified version, not made or endorsed by the Python Software Foundation. File > New opens another window, and Run File starts a program. exit() ends Python. To add packages, use pip in Terminal."
#define APP_PROGRAM "Python"
#define APP_INSTALLER "Install " PYTHON
#define APP_SSH 0
#define APP_MISSING "[ -x /usr/bin/python3 ] || { echo 'Python is not in the folder Unix. Open Install " PYTHON " on its disk.'; read -r; exit; }; "
#define APP_NEW APP_MISSING "exec python3"
/* After the program the prompt comes, with its names: its output stays to be read. */
#define APP_RUN "Run File"
#define APP_OPEN APP_MISSING "cd \"${1%/*}/\"; exec python3 -i \"$1\""
#define APP_NOT_TEXT "is not a program in Python: those are text files."
