using System;
using System.Collections.Generic;
using System.IO;
using System.Net.Sockets;
using System.Text;

class Batch
{
    // 用法: Batch <host> <port> <listFile> <outDir>
    // listFile 格式: 每个请求以 "### <name>" 开头，随后是原始 HTTP 报文的若干行，直到下一个 ### 或文件结束
    static void Main(string[] args)
    {
        string host = args[0];
        int port = int.Parse(args[1]);
        string listFile = args[2];
        string outDir = args[3];
        if (!Directory.Exists(outDir)) Directory.CreateDirectory(outDir);

        string[] lines = File.ReadAllLines(listFile);
        List<string> names = new List<string>();
        List<StringBuilder> reqs = new List<StringBuilder>();
        StringBuilder cur = null;
        foreach (string line in lines)
        {
            if (line.StartsWith("### "))
            {
                cur = new StringBuilder();
                names.Add(line.Substring(4).Trim());
                reqs.Add(cur);
            }
            else if (cur != null)
            {
                cur.Append(line).Append("\r\n");
            }
        }

        for (int i = 0; i < names.Count; i++)
        {
            string name = names[i];
            byte[] body = Encoding.UTF8.GetBytes(reqs[i].ToString());
            string status = "CONNFAIL";
            byte[] resp = new byte[0];
            try
            {
                using (TcpClient c = new TcpClient())
                {
                    c.Connect(host, port);
                    using (NetworkStream s = c.GetStream())
                    {
                        s.ReadTimeout = 25000;
                        s.WriteTimeout = 25000;
                        s.Write(body, 0, body.Length);
                        s.Flush();
                        MemoryStream ms = new MemoryStream();
                        byte[] buf = new byte[32768];
                        while (true)
                        {
                            int n;
                            try { n = s.Read(buf, 0, buf.Length); } catch { break; }
                            if (n <= 0) break;
                            ms.Write(buf, 0, n);
                        }
                        resp = ms.ToArray();
                    }
                }
                status = FirstLine(resp);
            }
            catch (Exception ex)
            {
                status = "ERR " + ex.GetType().Name;
            }
            string safe = name.Replace("/", "_").Replace("\\", "_").Replace("?", "_").Replace("&", "_").Replace("=", "_").Replace(":", "_").Replace(" ", "_");
            if (safe.Length > 90) safe = safe.Substring(0, 90);
            File.WriteAllBytes(Path.Combine(outDir, safe + ".bin"), resp);
            Console.WriteLine(name + "\t" + status + "\t" + resp.Length);
        }
    }

    static string FirstLine(byte[] resp)
    {
        if (resp.Length == 0) return "EMPTY";
        int end = 0;
        while (end < resp.Length && resp[end] != 10) end++;
        string s = Encoding.ASCII.GetString(resp, 0, end).Trim();
        // 找 Content-Length
        string all = Encoding.ASCII.GetString(resp, 0, Math.Min(resp.Length, 4096));
        int idx = all.IndexOf("Content-Length:", StringComparison.OrdinalIgnoreCase);
        if (idx >= 0)
        {
            int e = all.IndexOf("\r\n", idx);
            if (e > idx) s += " [" + all.Substring(idx + 15, e - idx - 15).Trim() + "]";
        }
        return s;
    }
}
