/* python.h: the application Python: Terminal's windows (brush-classic-mac/terminal/app.h) with python3 in them. */
#define APP "Python"
#define APP_CREATOR 'bPyt'
#define APP_ABOUT "Python 3.15 for Mac OS 9. File > New opens another window, and Run File starts a program. exit() ends Python. To add packages, use pip in Terminal."
#define APP_PROGRAM "Python"
#define APP_INSTALLER "Install Python"
#define APP_SSH 0
#define APP_MISSING "[ -x /usr/bin/python3 ] || { echo 'Python is not in the folder Unix. Open Install Python on its disk.'; read -r; exit; }; "
#define APP_NEW APP_MISSING "exec python3"
/* After the program the prompt comes, with its names: its output stays to be read. */
#define APP_RUN "Run File"
#define APP_OPEN APP_MISSING "cd \"${1%/*}/\"; exec python3 -i \"$1\""
#define APP_NOT_TEXT "is not a program in Python: those are text files."
