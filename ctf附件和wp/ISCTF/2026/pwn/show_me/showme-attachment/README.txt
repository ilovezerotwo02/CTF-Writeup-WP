本题附件：

  pwn
  libc.so.6
  ld-linux-x86-64.so.2

pwn 的解释器是相对路径 ./ld-linux-x86-64.so.2，并依赖同目录的
./libc.so.6。请保持三个文件在同一目录，并在该目录运行：

  chmod +x pwn ld-linux-x86-64.so.2
  ./pwn

不要重命名或替换 libc.so.6 / ld-linux-x86-64.so.2。
