package ctf.blueshark.web;

/* loaded from: Pages.class */
public final class Pages {
    private Pages() {
    }

    public static java.lang.String index() {
        java.util.Map<java.lang.String, java.lang.Boolean> progress = progress();
        boolean open = open();
        return "<!doctype html>\n<html lang=\"zh\">\n<head>\n<meta charset=\"utf-8\">\n<title>小蓝鲨的书屋</title>\n<style>\n  body{margin:0;min-height:100vh;color:#f3e6cf;font-family:Georgia,serif;\n       background:radial-gradient(circle at 50%% 18%%,#2a2118 0,#140e0a 46%%,#0a0705 100%%)}\n  header{padding:46px 8vw 0;text-align:center}\n  h1{margin:0;font-weight:normal;letter-spacing:.42em;font-size:1.7rem;color:#f6e7c1}\n  p.lead{color:#b7a78f;max-width:36rem;margin:12px auto 0;line-height:1.7}\n  .room{padding:34px 4vw 0}\n  .shelf{display:flex;justify-content:center;align-items:flex-start;gap:34px;padding:46px 20px 30px;flex-wrap:wrap}\n  a.tome{position:relative;display:block;width:230px;height:168px;text-decoration:none;color:#3a2a14;overflow:visible;border-radius:3px;box-sizing:border-box;transition:transform .15s ease}\n  a.tome:hover{transform:translateY(-8px)}\n  a.tome .board{position:absolute;inset:0;border-radius:3px;box-shadow:0 16px 22px rgba(0,0,0,.5)}\n  a.tome .edge{position:absolute;top:7px;bottom:7px;width:9px;\n               background:repeating-linear-gradient(90deg,#f4ecd8 0 1px,#e4d3ae 1px 2px)}\n  a.tome .edge.l{left:8px} a.tome .edge.r{right:8px}\n  a.tome .leaf{position:absolute;top:7px;bottom:7px;width:42%%;box-sizing:border-box;padding:12px 9px;\n               background:#fbf6ea;display:flex;flex-direction:column;justify-content:space-between;\n               box-shadow:inset 0 0 10px rgba(90,60,20,.18)}\n  a.tome .leaf.left{left:16px;border-radius:2px 0 0 2px}\n  a.tome .leaf.right{right:16px;border-radius:0 2px 2px 0}\n  a.tome .leaf::before{content:\"\";position:absolute;left:8px;right:8px;top:30px;bottom:14px;\n                       background-image:repeating-linear-gradient(180deg,transparent 0 5px,rgba(80,60,30,.16) 6px)}\n  a.tome strong{position:relative;font-size:.92rem;line-height:1.35}\n  a.tome em{position:relative;font-style:italic;font-size:.75rem;color:#8a6a3a}\n  a.tome .ribbon{position:absolute;top:7px;left:49%%;width:8px;height:126%%;\n                 clip-path:polygon(0 0,100%% 0,100%% 84%%,50%% 100%%,0 84%%)}\n  a.cc .board{background:#24506f} a.cc .ribbon{background:#9fd0ea}\n  a.random .board{background:#2c5a40} a.random .ribbon{background:#b7e6c6}\n  a.reflect .board{background:#6b5420} a.reflect .ribbon{background:#f0d78a}\n  a.got .board{box-shadow:0 0 0 2px #d4a24a, 0 16px 22px rgba(0,0,0,.5)}\n  a.got em{color:#8a5a12;font-style:normal}\n  .plinth{height:26px;margin:0 6vw;border-radius:3px;\n          background:linear-gradient(#6b4a2a,#3d2814 55%%,#2a1b0e);\n          box-shadow:0 10px 18px rgba(0,0,0,.5), inset 0 2px 0 rgba(255,255,255,.2)}\n  .door{display:block;margin:26px auto 0;width:min(460px,86vw);text-align:center;text-decoration:none;\n         color:#6d6256;border:1px solid #3a2c20;border-radius:8px 8px 2px 2px;padding:18px;\n         background:repeating-linear-gradient(90deg,#241910,#241910 22px,#1c140d 22px,#1c140d 26px)}\n  .door.open{color:#ffe7b0;border-color:#d4a24a;\n              background:radial-gradient(circle at 50%% 40%%,#6b4a1e,#2a1b0c 70%%);\n              box-shadow:0 0 24px rgba(212,162,74,.35)}\n  .dim{pointer-events:none}\n  footer{padding:30px 8vw 46px;color:#7d6d5c;font-size:.85rem;text-align:center}\n</style>\n</head>\n<body>\n<header>\n  <h1>小蓝鲨的书屋</h1>\n  <p class=\"lead\">桌上摊着三本书。点开一本，里面是这一关要你交的东西。三本都点头，暗门才会开，旗就写在门上。</p>\n</header>\n<div class=\"room\">\n  <section class=\"shelf\">\n    %s\n    %s\n    %s\n  </section>\n  <div class=\"plinth\"></div>\n  %s\n</div>\n<footer>书屋只收文字。会咬人的东西，门口就被拦下了。</footer>\n</body></html>\n\n".formatted(book("cc", "你真的会 CC 链吗", progress), book("random", "可莉炸弹！！！", progress), book("reflect", "反射要怎么绕过呢", progress), door(open));
    }

    private static java.lang.String book(java.lang.String id, java.lang.String title, java.util.Map<java.lang.String, java.lang.Boolean> progress) {
        boolean got = java.lang.Boolean.TRUE.equals(progress.get(id));
        java.lang.Object[] objArr = new java.lang.Object[5];
        objArr[0] = id;
        objArr[1] = got ? " got" : "";
        objArr[2] = where(id);
        objArr[3] = title;
        objArr[4] = got ? "已收下" : "未点亮";
        return "<a class=\"tome %s%s\" href=\"%s\">\n  <i class=\"board\"></i>\n  <i class=\"edge l\"></i><i class=\"edge r\"></i>\n  <span class=\"leaf left\"><strong>%s</strong></span>\n  <i class=\"ribbon\"></i>\n  <span class=\"leaf right\"><em>%s</em></span>\n</a>\n".formatted(objArr);
    }

    private static java.lang.String where(java.lang.String id) {
        return "/" + id + "/";
    }

    private static java.lang.String door(boolean open) {
        if (!open) {
            return "<a class=\"door dim\">暗门还关着 · 三本书都还没点头</a>\n";
        }
        return "<div class=\"door open\"><code>%s</code></div>\n".formatted(escape(flag()));
    }

    public static java.lang.String bookPage(java.lang.String id, java.lang.String title, java.lang.String hint, java.lang.String endpoint, java.lang.String form) {
        return "<!doctype html>\n<html lang=\"zh\"><head><meta charset=\"utf-8\"><title>%s</title>\n<style>\n  body{margin:0;min-height:100vh;color:#f3e6cf;font-family:Georgia,serif;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50%% 0,#2a2118,#0e0a07 70%%)}\n  main{width:min(640px,90vw);background:#1c140e;border:1px solid #6b4a2a;border-radius:10px;padding:36px 40px;box-shadow:0 24px 40px rgba(0,0,0,.5)}\n  a{color:#e0b15a}\n  h1{font-weight:normal;letter-spacing:.08em;text-align:center}\n  form{margin-top:22px}\n  textarea,input[type=file],input[type=text]{display:block;width:100%%;box-sizing:border-box;margin:8px 0 14px;background:#120e0a;color:#f3e6cf;border:1px solid #6b4a2a;border-radius:4px;padding:8px}\n  textarea{min-height:120px}\n  button{background:#d4a24a;color:#2a1b0c;border:0;padding:9px 18px;cursor:pointer;border-radius:3px}\n  code{color:#e7c98a}\n</style></head>\n<body>\n<main>\n<p><a href=\"%s\">← 回书屋</a></p>\n<h1>%s</h1>\n<p>%s</p>\n%s\n</main>\n</body></html>\n".formatted(title, home(id), title, hint, form);
    }

    private static java.lang.String home(java.lang.String id) {
        return "/";
    }

    private static boolean lobby() {
        try {
            java.lang.Class.forName("ctf.blueshark.Shelf");
            return true;
        } catch (java.lang.ClassNotFoundException e) {
            return false;
        }
    }

    private static java.util.Map<java.lang.String, java.lang.Boolean> progress() {
        if (!lobby()) {
            return remoteProgress();
        }
        try {
            return (java.util.Map) java.lang.Class.forName("ctf.blueshark.Shelf").getMethod("progress", new java.lang.Class[0]).invoke(null, new java.lang.Object[0]);
        } catch (java.lang.ReflectiveOperationException e) {
            return java.util.Map.of();
        }
    }

    private static boolean open() {
        if (!lobby()) {
            return ctf.blueshark.Lobby.open();
        }
        try {
            return ((java.lang.Boolean) java.lang.Class.forName("ctf.blueshark.Shelf").getMethod("open", new java.lang.Class[0]).invoke(null, new java.lang.Object[0])).booleanValue();
        } catch (java.lang.ReflectiveOperationException e) {
            return false;
        }
    }

    private static java.lang.String flag() {
        try {
            return (java.lang.String) java.lang.Class.forName("ctf.blueshark.Shelf").getMethod("flag", new java.lang.Class[0]).invoke(null, new java.lang.Object[0]);
        } catch (java.lang.ReflectiveOperationException e) {
            return "";
        }
    }

    private static java.util.Map<java.lang.String, java.lang.Boolean> remoteProgress() {
        java.util.Map<java.lang.String, java.lang.Boolean> out = new java.util.LinkedHashMap<>();
        try {
            java.net.http.HttpRequest request = java.net.http.HttpRequest.newBuilder(java.net.URI.create(ctf.blueshark.Lobby.base() + "/progress")).timeout(java.time.Duration.ofSeconds(3L)).GET().build();
            java.lang.String body = (java.lang.String) java.net.http.HttpClient.newHttpClient().send(request, java.net.http.HttpResponse.BodyHandlers.ofString()).body();
            for (java.lang.String part : body.trim().split(" ")) {
                int eq = part.indexOf(61);
                if (eq > 0) {
                    out.put(part.substring(0, eq), java.lang.Boolean.valueOf("1".equals(part.substring(eq + 1))));
                }
            }
        } catch (java.lang.Exception e) {
        }
        return out;
    }

    public static java.lang.String ccForm() {
        return "<form method=\"post\" action=\"\">\n  <label>序列化数据的 base64</label>\n  <textarea name=\"b64\" placeholder=\"rO0AB...\"></textarea>\n  <button type=\"submit\">投进这本书</button>\n</form>\n";
    }

    public static java.lang.String reflectForm() {
        return "<form method=\"post\" action=\"\">\n  <label>序列化数据的 base64</label>\n  <textarea name=\"b64\" placeholder=\"rO0AB...\"></textarea>\n  <button type=\"submit\">交给这本书</button>\n</form>\n<p><a href=\"latch.jar\">latch.jar</a></p>\n";
    }

    public static java.lang.String plain(java.lang.String body) {
        return "<!doctype html><html lang=\"zh\"><head><meta charset=\"utf-8\">\n<style>\n  body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50%% 0,#2a2118,#0e0a07 70%%);color:#f3e6cf;font-family:Georgia,serif}\n  main{width:min(560px,88vw);text-align:center;background:#1c140e;border:1px solid #6b4a2a;border-radius:10px;padding:40px;box-shadow:0 24px 40px rgba(0,0,0,.5)}\n  pre{white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:1rem}\n  a{color:#e0b15a}\n</style></head>\n<body><main><pre>%s</pre><p><a href=\"/\">回书架</a></p></main></body></html>\n".formatted(escape(body));
    }

    static java.lang.String escape(java.lang.String s) {
        if (s == null) {
            return "";
        }
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;");
    }
}
