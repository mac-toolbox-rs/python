import socket,sys,time,subprocess
# type.py SOCKET [text | "sleep N" | "shot FILE.png"]...: types lines on the keyboard of a Mac in QEMU (its SOCKET is qemu.sock beside the disks), and takes pictures of its screen
s=socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); s.settimeout(10)
def cmd(c):
    s.sendall(c.encode()+b'\n'); b=b''
    while not b.endswith(b'(qemu) '): b+=s.recv(65536)
b=b''
while not b.endswith(b'(qemu) '): b+=s.recv(65536)
N={' ':'spc','-':'minus','=':'equal','[':'bracket_left',']':'bracket_right',';':'semicolon',"'":'apostrophe','`':'grave_accent','\\':'backslash',',':'comma','.':'dot','/':'slash','\n':'ret'}
U=dict(zip('~!@#$%^&*()_+{}|:"<>?',['grave_accent']+list('1234567890')+['minus','equal','bracket_left','bracket_right','backslash','semicolon','apostrophe','comma','dot','slash']))
for a in sys.argv[2:]:
    if a.startswith('sleep '): time.sleep(float(a[6:])); continue
    if a.startswith('shot '):
        p=a[5:]; cmd('screendump '+p+'.ppm'); time.sleep(.5); subprocess.run(['sips','-s','format','png',p+'.ppm','--out',p],stdout=subprocess.DEVNULL); continue
    for c in a+'\n':
        k=N.get(c) or ('shift-'+U[c] if c in U else 'shift-'+c.lower() if c.isupper() else c); cmd('sendkey '+k+' 40'); time.sleep(.07)
