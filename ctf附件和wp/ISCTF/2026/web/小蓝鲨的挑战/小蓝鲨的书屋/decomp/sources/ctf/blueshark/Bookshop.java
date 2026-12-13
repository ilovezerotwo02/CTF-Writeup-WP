package ctf.blueshark;

/* loaded from: Bookshop.class */
public final class Bookshop {
    public static void main(java.lang.String[] args) throws java.lang.Exception {
        int port = java.lang.Integer.parseInt(java.lang.System.getenv().getOrDefault("PORT", "8080"));
        org.eclipse.jetty.server.Server server = new org.eclipse.jetty.server.Server(port);
        org.eclipse.jetty.servlet.ServletContextHandler context = new org.eclipse.jetty.servlet.ServletContextHandler(0);
        context.setContextPath("/");
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.Bookshop.IndexServlet()), "/");
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.Bookshop.OfferServlet()), "/offer");
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.Bookshop.DoorServlet()), "/door");
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.Bookshop.ProgressServlet()), "/progress");
        context.addServlet(new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.web.SceneServlet()), "/static/*");
        org.eclipse.jetty.servlet.ServletHolder gate = new org.eclipse.jetty.servlet.ServletHolder(new ctf.blueshark.Bookshop.GateServlet());
        for (java.lang.String book : new java.lang.String[]{"cc", "random", "reflect"}) {
            context.addServlet(gate, "/" + book);
            context.addServlet(gate, "/" + book + "/*");
        }
        server.setHandler(context);
        server.start();
        java.lang.System.out.println("blue-shark-lobby listening on " + port);
        server.join();
    }

    /* loaded from: Bookshop$IndexServlet.class */
    public static final class IndexServlet extends jakarta.servlet.http.HttpServlet {
        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            resp.setContentType("text/html; charset=utf-8");
            resp.getWriter().write(ctf.blueshark.web.Pages.index());
        }
    }

    /* loaded from: Bookshop$OfferServlet.class */
    public static final class OfferServlet extends jakarta.servlet.http.HttpServlet {
        protected void doPost(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            java.lang.String book = req.getParameter("book");
            java.lang.String text = req.getParameter("text");
            if (text == null) {
                text = new java.lang.String(req.getInputStream().readNBytes(200), java.nio.charset.StandardCharsets.UTF_8);
            }
            resp.setContentType("text/plain; charset=utf-8");
            resp.getWriter().write(ctf.blueshark.Shelf.offer(book, text));
        }
    }

    /* loaded from: Bookshop$DoorServlet.class */
    public static final class DoorServlet extends jakarta.servlet.http.HttpServlet {
        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            resp.setContentType("text/plain; charset=utf-8");
            resp.getWriter().write(ctf.blueshark.Shelf.open() ? "open" : "shut");
        }
    }

    /* loaded from: Bookshop$ProgressServlet.class */
    public static final class ProgressServlet extends jakarta.servlet.http.HttpServlet {
        protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            java.lang.StringBuilder line = new java.lang.StringBuilder();
            ctf.blueshark.Shelf.progress().forEach((book, got) -> {
                line.append(book).append(got.booleanValue() ? "=1 " : "=0 ");
            });
            resp.setContentType("text/plain; charset=utf-8");
            resp.getWriter().write(line.toString().trim());
        }
    }

    /* loaded from: Bookshop$GateServlet.class */
    public static final class GateServlet extends jakarta.servlet.http.HttpServlet {
        private static final java.util.Map<java.lang.String, java.lang.Integer> PORTS = java.util.Map.of("cc", 8081, "random", 8082, "reflect", 8083);

        protected void service(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
            java.net.http.HttpRequest.BodyPublisher ofByteArray;
            java.lang.String uri = req.getRequestURI();
            java.lang.String book = uri.substring(1);
            int slash = book.indexOf(47);
            java.lang.String rest = "/";
            if (slash >= 0) {
                rest = book.substring(slash);
                book = book.substring(0, slash);
            }
            java.lang.Integer port = PORTS.get(book);
            if (port == null) {
                resp.sendError(404);
                return;
            }
            java.lang.String query = req.getQueryString();
            java.net.URI target = java.net.URI.create("http://127.0.0.1:" + port + rest + (query == null ? "" : "?" + query));
            byte[] body = req.getInputStream().readNBytes(2000000);
            java.net.http.HttpRequest.Builder timeout = java.net.http.HttpRequest.newBuilder(target).timeout(java.time.Duration.ofSeconds(90L));
            java.lang.String method = req.getMethod();
            if (body.length == 0) {
                ofByteArray = java.net.http.HttpRequest.BodyPublishers.noBody();
            } else {
                ofByteArray = java.net.http.HttpRequest.BodyPublishers.ofByteArray(body);
            }
            java.net.http.HttpRequest.Builder builder = timeout.method(method, ofByteArray);
            java.lang.String type = req.getContentType();
            if (type != null) {
                builder.header("Content-Type", type);
            }
            try {
                java.net.http.HttpResponse<byte[]> answer = java.net.http.HttpClient.newBuilder().followRedirects(java.net.http.HttpClient.Redirect.NEVER).build().send(builder.build(), java.net.http.HttpResponse.BodyHandlers.ofByteArray());
                java.util.Optional firstValue = answer.headers().firstValue("content-type");
                java.util.Objects.requireNonNull(resp);
                firstValue.ifPresent(resp::setContentType);
                answer.headers().firstValue("location").ifPresent(loc -> {
                    resp.setHeader("Location", publicLocation(loc));
                });
                resp.setStatus(answer.statusCode());
                resp.getOutputStream().write((byte[]) answer.body());
            } catch (java.io.IOException e) {
                resp.sendError(502);
            } catch (java.lang.InterruptedException e2) {
                java.lang.Thread.currentThread().interrupt();
                resp.sendError(502);
            }
        }

        private static java.lang.String publicLocation(java.lang.String loc) {
            try {
                java.net.URI uri = java.net.URI.create(loc);
                if (uri.getHost() == null) {
                    return loc;
                }
                java.lang.String path = uri.getRawPath();
                if (path != null) {
                    if (!path.isEmpty()) {
                        return path;
                    }
                }
                return "/";
            } catch (java.lang.IllegalArgumentException e) {
                return "/";
            }
        }
    }
}
