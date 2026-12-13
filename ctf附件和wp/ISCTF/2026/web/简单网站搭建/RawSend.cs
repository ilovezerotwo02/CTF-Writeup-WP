using System;
using System.IO;
using System.Net.Sockets;
using System.Text;

class RawSend
{
    static int Main(string[] args)
    {
        // args: host port reqFile outFile
        string host = args[0];
        int port = int.Parse(args[1]);
        string reqFile = args[2];
        string outFile = args[3];

        string req = File.ReadAllText(reqFile);
        req = req.Replace("\r\n", "\n").Replace("\n", "\r\n");
        byte[] body = Encoding.UTF8.GetBytes(req);

        using (TcpClient c = new TcpClient())
        {
            c.Connect(host, port);
            using (NetworkStream s = c.GetStream())
            {
                s.ReadTimeout = 30000;
                s.WriteTimeout = 30000;
                s.Write(body, 0, body.Length);
                s.Flush();

                MemoryStream ms = new MemoryStream();
                byte[] buf = new byte[16384];
                while (true)
                {
                    int n;
                    try { n = s.Read(buf, 0, buf.Length); }
                    catch { break; }
                    if (n <= 0) break;
                    ms.Write(buf, 0, n);
                }
                byte[] resp = ms.ToArray();
                File.WriteAllBytes(outFile, resp);
                Console.WriteLine("bytes=" + resp.Length);
            }
        }
        return 0;
    }
}
