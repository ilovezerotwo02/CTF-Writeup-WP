package ctf.blueshark.book;

/* loaded from: ReflectBook.class */
public final class ReflectBook {
    public static void main(java.lang.String[] args) throws java.lang.Exception {
        int port = java.lang.Integer.parseInt(java.lang.System.getenv().getOrDefault("PORT", "8083"));
        org.eclipse.jetty.server.Server server = new org.eclipse.jetty.server.Server(port);
        org.eclipse.jetty.servlet.ServletContextHandler context = new org.eclipse.jetty.servlet.ServletContextHandler(0);
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.book.ReflectBook.Servlet()), "/");
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.book.ReflectBook.JarServlet()), "/latch.jar");
        server.setHandler(context);
        server.start();
        java.lang.System.out.println("blue-shark-reflect listening on " + port);
        server.join();
    }

    /* loaded from: ReflectBook$Servlet.class */
    public static final class Servlet extends jakarta.servlet.http.HttpServlet {
        private static final java.lang.String HINT = "先把 latch.jar 拿去看。这本书只收 base64，以 rO0 开头。";

        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            page(resp);
        }

        protected void doPost(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            try {
                ctf.blueshark.book.ModuleGate.examine(body(req));
            } catch (java.lang.Throwable th) {
            }
            resp.setStatus(303);
            resp.setHeader("Location", "/");
        }

        private static void page(jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            resp.setContentType("text/html; charset=utf-8");
            resp.getWriter().write(ctf.blueshark.web.Pages.bookPage("reflect", "反射要怎么绕过呢", HINT, "/", ctf.blueshark.web.Pages.ccForm()));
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

    /* loaded from: ReflectBook$JarServlet.class */
    public static final class JarServlet extends jakarta.servlet.http.HttpServlet {
        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            resp.setContentType("application/java-archive");
            resp.setHeader("Content-Disposition", "attachment; filename=\"latch.jar\"");
            java.io.InputStream in = ctf.blueshark.book.ReflectBook.class.getResourceAsStream("/latch.jar");
            try {
                if (in == null) {
                    resp.sendError(404);
                    if (in != null) {
                        in.close();
                        return;
                    }
                    return;
                }
                in.transferTo(resp.getOutputStream());
                if (in != null) {
                    in.close();
                }
            } catch (java.lang.Throwable th) {
                if (in != null) {
                    try {
                        in.close();
                    } catch (java.lang.Throwable th2) {
                        th.addSuppressed(th2);
                    }
                }
                throw th;
            }
        }
    }
}
