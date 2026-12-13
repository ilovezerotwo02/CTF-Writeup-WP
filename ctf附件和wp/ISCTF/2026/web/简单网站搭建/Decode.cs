using System;
using System.IO;
using System.Text;

class Decode
{
    // 用法: Decode <binFile>  或  Decode <dir>
    static void Main(string[] args)
    {
        string target = args[0];
        if (Directory.Exists(target))
        {
            foreach (string f in Directory.GetFiles(target, "*.bin"))
            {
                Console.WriteLine("===== " + Path.GetFileName(f));
                Console.WriteLine(DecodeOne(File.ReadAllBytes(f)));
            }
        }
        else
        {
            Console.WriteLine(DecodeOne(File.ReadAllBytes(target)));
        }
    }

    public static string DecodeOne(byte[] raw)
    {
        int hdrEnd = FindHdrEnd(raw);
        string headers = hdrEnd > 0 ? Encoding.UTF8.GetString(raw, 0, hdrEnd) : "";
        int bodyStart = hdrEnd + 4;
        if (bodyStart > raw.Length) bodyStart = raw.Length;
        bool chunked = headers.IndexOf("Transfer-Encoding: chunked", StringComparison.OrdinalIgnoreCase) >= 0;
        int len = raw.Length - bodyStart;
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
            body = new byte[len];
            Array.Copy(raw, bodyStart, body, 0, len);
        }
        return headers + "\r\n--- DECODED BODY (" + body.Length + " bytes) ---\r\n" + Encoding.UTF8.GetString(body);
    }

    static int FindHdrEnd(byte[] raw)
    {
        for (int i = 0; i + 3 < raw.Length; i++)
            if (raw[i] == 13 && raw[i + 1] == 10 && raw[i + 2] == 13 && raw[i + 3] == 10) return i;
        return -1;
    }
}
