using System;
using System.IO;
using System.Text;

class BodyOut
{
    // 用法: BodyOut <binFile> <outFile>  —— 只输出解码后的 body
    static void Main(string[] args)
    {
        byte[] raw = File.ReadAllBytes(args[0]);
        int hdrEnd = FindHdrEnd(raw);
        string headers = hdrEnd > 0 ? Encoding.ASCII.GetString(raw, 0, hdrEnd) : "";
        int bodyStart = hdrEnd + 4;
        if (bodyStart > raw.Length) bodyStart = raw.Length;
        bool chunked = headers.IndexOf("Transfer-Encoding: chunked", StringComparison.OrdinalIgnoreCase) >= 0;
        byte[] body;
        if (chunked)
        {
            MemoryStream ms = new MemoryStream();
            int p = bodyStart;
            while (p < raw.Length)
            {
                int le = p;
                while (le < raw.Length && !(raw[le] == 13 && le + 1 < raw.Length && raw[le + 1] == 10)) le++;
                string sz = Encoding.ASCII.GetString(raw, p, le - p).Trim();
                int semi = sz.IndexOf(';');
                if (semi >= 0) sz = sz.Substring(0, semi);
                int n;
                if (!int.TryParse(sz, System.Globalization.NumberStyles.HexNumber, null, out n)) break;
                p = le + 2;
                if (n == 0) break;
                if (p + n > raw.Length) n = raw.Length - p;
                ms.Write(raw, p, n);
                p += n + 2;
            }
            body = ms.ToArray();
        }
        else
        {
            int len = raw.Length - bodyStart;
            body = new byte[len];
            Array.Copy(raw, bodyStart, body, 0, len);
        }
        File.WriteAllBytes(args[1], body);
        Console.WriteLine("body=" + body.Length);
    }

    static int FindHdrEnd(byte[] raw)
    {
        for (int i = 0; i + 3 < raw.Length; i++)
            if (raw[i] == 13 && raw[i + 1] == 10 && raw[i + 2] == 13 && raw[i + 3] == 10) return i;
        return -1;
    }
}
