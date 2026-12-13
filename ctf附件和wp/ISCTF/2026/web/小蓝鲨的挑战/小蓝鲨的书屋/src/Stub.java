public class Stub {
    public static void main(String[] a) throws Exception {
        com.sun.net.httpserver.HttpServer s = com.sun.net.httpserver.HttpServer.create(new java.net.InetSocketAddress("127.0.0.1", 8080), 0);
        s.createContext("/", ex -> {
            byte[] body = ex.getRequestBody().readAllBytes();
            String b = new String(body, "UTF-8");
            System.out.println("[STUB] " + ex.getRequestMethod() + " " + ex.getRequestURI() + " body=" + b);
            byte[] r = "accepted. still dark: none".getBytes("UTF-8");
            ex.sendResponseHeaders(200, r.length);
            ex.getResponseBody().write(r);
            ex.close();
        });
        s.start();
        System.out.println("stub on 8080");
        Thread.sleep(600000);
    }
}