using System;using System.IO;using System.Text;using System.Net.Sockets;
class Raw1{
 static void Main(string[] a){
  string host=a[0];int port=int.Parse(a[1]);string bf=a[2];string of=a[3];
  string body=File.ReadAllText(bf,Encoding.UTF8);
  byte[] bb=Encoding.UTF8.GetBytes(body);
  string req="POST /wp-json/batch/v1 HTTP/1.1\r\nHost: "+host+":"+port+"\r\nContent-Type: application/json\r\nAccept: */*\r\nContent-Length: "+bb.Length+"\r\nConnection: close\r\n\r\n";
  TcpClient c=new TcpClient();c.Connect(host,port);c.ReceiveTimeout=20000;
  NetworkStream s=c.GetStream();
  byte[] hb=Encoding.ASCII.GetBytes(req);s.Write(hb,0,hb.Length);s.Write(bb,0,bb.Length);s.Flush();
  MemoryStream ms=new MemoryStream();byte[] buf=new byte[8192];int n;
  try{while((n=s.Read(buf,0,buf.Length))>0)ms.Write(buf,0,n);}catch{}
  c.Close();File.WriteAllBytes(of,ms.ToArray());Console.WriteLine("bytes="+ms.Length);
 }
}