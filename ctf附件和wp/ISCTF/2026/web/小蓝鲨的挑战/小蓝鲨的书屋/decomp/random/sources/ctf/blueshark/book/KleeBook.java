package ctf.blueshark.book;

/* loaded from: KleeBook.class */
public final class KleeBook {
    public static final java.lang.String INSCRIPTION = "c3p0#PoolBackedDataSource";

    public static void main(java.lang.String[] args) throws java.lang.Exception {
        int port = java.lang.Integer.parseInt(java.lang.System.getenv().getOrDefault("PORT", "8082"));
        org.eclipse.jetty.server.Server server = new org.eclipse.jetty.server.Server(port);
        org.eclipse.jetty.servlet.ServletContextHandler context = new org.eclipse.jetty.servlet.ServletContextHandler(0);
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.book.KleeBook.Servlet()), "/");
        server.setHandler(context);
        server.start();
        java.lang.System.out.println("blue-shark-klee listening on " + port);
        server.join();
    }

    static java.lang.String nested(java.lang.Object back) {
        try {
            java.lang.Object value = ((java.util.Map) back.getClass().getMethod("getUserOverrides", new java.lang.Class[0]).invoke(back, new java.lang.Object[0])).get("word");
            if (value instanceof java.lang.String) {
                return (java.lang.String) value;
            }
            return null;
        } catch (java.lang.Throwable th) {
            return null;
        }
    }

    /* loaded from: KleeBook$Servlet.class */
    public static final class Servlet extends jakarta.servlet.http.HttpServlet {
        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            resp.setContentType("text/html; charset=utf-8");
            resp.getWriter().write(ctf.blueshark.web.Pages.bookPage("random", "可莉炸弹！！！", "可莉的炸弹会给你找到通关出口的。这本书只收 base64，以 rO0 开头。", "/", ctf.blueshark.web.Pages.ccForm()));
        }

        protected void doPost(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            try {
                java.io.ObjectInputStream in = new java.io.ObjectInputStream(new java.io.ByteArrayInputStream(body(req)));
                try {
                    java.lang.Object back = in.readObject();
                    in.close();
                    if (ctf.blueshark.book.KleeBook.INSCRIPTION.equals(ctf.blueshark.book.KleeBook.nested(back))) {
                        ctf.blueshark.web.Shell.submit("random", ctf.blueshark.book.KleeBook.INSCRIPTION.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                    }
                } finally {
                }
            } catch (java.lang.Throwable th) {
            }
            resp.setStatus(303);
            resp.setHeader("Location", "/");
        }

        private static byte[] body(jakarta.servlet.http.HttpServletRequest req) throws java.io.IOException {
            java.lang.String text = req.getParameter("b64");
            if (text == null) {
                text = new java.lang.String(req.getInputStream().readNBytes(1000000), java.nio.charset.StandardCharsets.US_ASCII);
            }
            java.lang.String text2 = text.replaceAll("\\s", "");
            if (!text2.startsWith("rO0")) {
                throw new java.lang.IllegalArgumentException("want base64");
            }
            return java.util.Base64.getMimeDecoder().decode(text2);
        }
    }
}
