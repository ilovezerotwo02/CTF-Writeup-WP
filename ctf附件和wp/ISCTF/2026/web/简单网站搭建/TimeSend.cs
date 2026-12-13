using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net.Sockets;
using System.Text;

class TimeSend
{
    // 用法: TimeSend <host> <port> <listFile> <outDir>
    // listFile 同 Batch 格式；输出每个请求的状态、耗时、长度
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
            else if (cur != null) cur.Append(line).Append("\r\n");
        }

        for (int i = 0; i < names.Count; i++)
        {
            byte[] body = Encoding.UTF8.GetBytes(reqs[i].ToString());
            string status = "CONNFAIL";
            byte[] resp = new byte[0];
            Stopwatch sw = Stopwatch.StartNew();
            try
            {
                using (TcpClient c = new TcpClient())
                {
                    c.Connect(host, port);
                    using (NetworkStream s = c.GetStream())
                    {
                        s.ReadTimeout = 60000;
                        s.WriteTimeout = 30000;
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
                int e = 0;
                while (e < resp.Length && resp[e] != 10) e++;
                status = Encoding.ASCII.GetString(resp, 0, e).Trim();
            }
            catch (Exception ex) { status = "ERR " + ex.GetType().Name; }
            sw.Stop();
            string safe = names[i].Replace("/", "_").Replace("\\", "_").Replace("?", "_").Replace("&", "_").Replace("=", "_").Replace(":", "_").Replace(" ", "_").Replace("%", "pct");
            if (safe.Length > 90) safe = safe.Substring(0, 90);
            File.WriteAllBytes(Path.Combine(outDir, safe + ".bin"), resp);
            Console.WriteLine(string.Format("{0,-45}\t{1,-28}\t{2,8:F3}s\t{3}", names[i], status, sw.Elapsed.TotalSeconds, resp.Length));
        }
    }
}
