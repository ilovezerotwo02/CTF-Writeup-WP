import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
p = subprocess.run([r'.\ez_wuwa.exe'], input=b'', capture_output=True, timeout=30)
print('rc', p.returncode)
print('--- stdout')
print(p.stdout.decode('utf-8', 'replace')[:4000])
print('--- stderr')
print(p.stderr.decode('utf-8', 'replace')[:2000])
