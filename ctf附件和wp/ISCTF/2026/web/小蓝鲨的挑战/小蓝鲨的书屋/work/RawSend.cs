using System;
using System.IO;
using System.Net.Sockets;
using System.Text;

class RawSend {
    static void Main(string[] a) {
        string host = a[0]; int port = int.Parse(a[1]);
        byte[] body = File.ReadAllBytes(a[2]);
        string req = "POST " + a[3] + " HTTP/1.1\r\n" +
                     "Host: " + host + ":" + port + "\r\n" +
                     "Content-Type: application/x-www-form-urlencoded\r\n" +
                     "Content-Length: " + body.Length + "\r\n" +
                     "Connection: close\r\n\r\n";
        byte[] head = Encoding.ASCII.GetBytes(req);
        using (TcpClient c = new TcpClient()) {
            c.Connect(host, port);
            using (NetworkStream s = c.GetStream()) {
                s.Write(head, 0, head.Length);
                s.Write(body, 0, body.Length);
                s.Flush();
                using (MemoryStream ms = new MemoryStream()) {
                    byte[] buf = new byte[8192]; int n;
                    while ((n = s.Read(buf, 0, buf.Length)) > 0) ms.Write(buf, 0, n);
                    Console.Write(Encoding.UTF8.GetString(ms.ToArray()));
                }
            }
        }
    }
}