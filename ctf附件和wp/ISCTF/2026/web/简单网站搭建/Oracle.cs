using System;
using System.Collections.Generic;
using System.IO;
using System.Net.Sockets;
using System.Text;

class Oracle
{
    // 用法: Oracle <host> <port> <dir> <wordFile> <outDir>
    // 对 <dir>/<word> 逐个 GET，打印状态码。500/200 视为存在，404 视为不存在
    static string host; static int port;

    static void Main(string[] args)
    {
        host = args[0];
        port = int.Parse(args[1]);
        string dir = args[2].TrimEnd('/');
        string wordFile = args[3];
        string outDir = args[4];
        if (!Directory.Exists(outDir)) Directory.CreateDirectory(outDir);

        string[] words = File.ReadAllLines(wordFile);
        Dictionary<string, int> seen = new Dictionary<string, int>();
        foreach (string raw in words)
        {
            string w = raw.Trim();
            if (w.Length == 0) continue;
            string path = dir + "/" + w;
            string req = "GET " + path + " HTTP/1.1\r\nHost: " + host + ":" + port
                + "\r\nUser-Agent: Mozilla/5.0\r\nAccept: */*\r\nConnection: close\r\n\r\n";
            int code = 0; int len = 0;
            try
            {
                using (TcpClient c = new TcpClient())
                {
                    c.Connect(host, port);
                    using (NetworkStream s = c.GetStream())
                    {
                        s.ReadTimeout = 20000;
                        byte[] b = Encoding.UTF8.GetBytes(req);
                        s.Write(b, 0, b.Length); s.Flush();
                        MemoryStream ms = new MemoryStream();
                        byte[] buf = new byte[16384];
                        while (true) { int n; try { n = s.Read(buf, 0, buf.Length); } catch { break; } if (n <= 0) break; ms.Write(buf, 0, n); }
                        byte[] r = ms.ToArray();
                        len = r.Length;
                        if (r.Length > 12)
                        {
                            string l = Encoding.ASCII.GetString(r, 0, Math.Min(64, r.Length));
                            int sp = l.IndexOf(' ');
                            if (sp >= 0) int.TryParse(l.Substring(sp + 1, 3), out code);
                        }
                    }
                }
            }
            catch { code = -1; }
            string tag = code == 404 ? "MISS" : (code == 200 ? "OK  " : (code == 500 ? "EXEC" : (code == 403 ? "DENY" : (code == 301 || code == 302 ? "REDIR" : code.ToString()))));
            if (tag != "MISS")
                Console.WriteLine(string.Format("{0,-6} {1,-4} {2,7}  {3}", tag, code, len, w));
        }
    }
}
