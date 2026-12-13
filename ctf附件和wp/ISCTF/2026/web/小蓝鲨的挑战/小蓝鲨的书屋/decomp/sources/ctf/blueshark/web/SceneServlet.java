package ctf.blueshark.web;

/* loaded from: SceneServlet.class */
public final class SceneServlet extends jakarta.servlet.http.HttpServlet {
    protected void doGet(jakarta.servlet.http.HttpServletRequest req, jakarta.servlet.http.HttpServletResponse resp) throws java.io.IOException {
        java.lang.String uri = req.getRequestURI();
        java.lang.String name = uri.substring(uri.lastIndexOf(47) + 1);
        if (!"study.svg".equals(name) && !"chamber.svg".equals(name)) {
            resp.sendError(404);
            return;
        }
        java.io.InputStream in = ctf.blueshark.web.SceneServlet.class.getResourceAsStream("/static/" + name);
        try {
            if (in == null) {
                resp.sendError(404);
                if (in != null) {
                    in.close();
                    return;
                }
                return;
            }
            resp.setContentType("image/svg+xml");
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
