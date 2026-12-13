param(
  [string]$Target = "110.42.47.164",
  [int]$Port = 32018,
  [string]$InDir = ".",
  [string]$ReqName = "req.txt",
  [string]$OutName = "resp.bin"
)
Set-Location $InDir
$req = [IO.File]::ReadAllText((Join-Path $InDir $ReqName))
$req = ($req -replace "`r`n", "`n") -replace "`n", "`r`n"
$c = New-Object System.Net.Sockets.TcpClient
$c.Connect($Target, $Port)
$s = $c.GetStream()
$s.ReadTimeout = 20000
$s.WriteTimeout = 20000
$b = [Text.Encoding]::UTF8.GetBytes($req)
$s.Write($b, 0, $b.Length)
$s.Flush()
$ms = New-Object IO.MemoryStream
$buf = New-Object byte[] 16384
while ($true) {
  try { $n = $s.Read($buf, 0, $buf.Length) } catch { break }
  if ($n -le 0) { break }
  $ms.Write($buf, 0, $n)
}
$c.Close()
[IO.File]::WriteAllBytes((Join-Path $InDir $OutName), $ms.ToArray())
"bytes=" + $ms.Length
