package ctf.blueshark.book;

/* loaded from: CcBook.class */
public final class CcBook {
    public static void main(java.lang.String[] args) throws java.lang.Exception {
        int port = java.lang.Integer.parseInt(java.lang.System.getenv().getOrDefault("PORT", "8081"));
        org.eclipse.jetty.server.Server server = new org.eclipse.jetty.server.Server(port);
        org.eclipse.jetty.servlet.ServletContextHandler context = new org.eclipse.jetty.servlet.ServletContextHandler(0);
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.book.CcBook.Servlet()), "/");
        server.setHandler(context);
        server.start();
        java.lang.System.out.println("blue-shark-cc listening on " + port);
        server.join();
    }

    /* loaded from: CcBook$Servlet.class */
    public static final class Servlet extends jakarta.servlet.http.HttpServlet {
        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            resp.setContentType("text/html; charset=utf-8");
            resp.getWriter().write(ctf.blueshark.web.Pages.bookPage("cc", "你真的会 CC 链吗", "这本书只收 base64，以 rO0 开头。黑名单开着。", "/", ctf.blueshark.web.Pages.ccForm()));
        }

        protected void doPost(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            try {
                byte[] raw = body(req);
                java.lang.Object obj = ctf.blueshark.book.SerialKiller.deserialize(raw);
                if (obj instanceof ctf.blueshark.book.ShelfNote) {
                    ctf.blueshark.book.ShelfNote note = (ctf.blueshark.book.ShelfNote) obj;
                    note.deliver();
                } else if (ctf.blueshark.book.ShelfNote.spoken()) {
                    ctf.blueshark.web.Shell.submit("cc", ctf.blueshark.book.ShelfNote.INSCRIPTION.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                }
            } catch (java.lang.Throwable th) {
            }
            shelf(resp);
        }

        private static void shelf(jakarta.servlet.http.HttpServletResponse resp) {
            resp.setStatus(303);
            resp.setHeader("Location", "/");
        }

        private static byte[] body(jakarta.servlet.http.HttpServletRequest req) throws java.lang.Exception {
            java.lang.String text = req.getParameter("b64");
            if (text == null) {
                text = new java.lang.String(req.getInputStream().readNBytes(1000000), java.nio.charset.StandardCharsets.US_ASCII);
            }
            java.lang.String text2 = text.replaceAll("\\s", "");
            if (!text2.startsWith("rO0")) {
                throw new java.lang.IllegalArgumentException("want base64, it starts with rO0");
            }
            return java.util.Base64.getMimeDecoder().decode(text2);
        }
    }
}
