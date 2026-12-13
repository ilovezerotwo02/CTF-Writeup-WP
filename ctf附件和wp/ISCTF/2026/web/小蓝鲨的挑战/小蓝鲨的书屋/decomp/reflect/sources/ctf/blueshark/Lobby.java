package ctf.blueshark;

/* loaded from: Lobby.class */
public final class Lobby {
    private static final java.net.http.HttpClient HTTP = java.net.http.HttpClient.newBuilder().connectTimeout(java.time.Duration.ofSeconds(3)).build();

    private Lobby() {
    }

    public static java.lang.String base() {
        java.lang.String configured = java.lang.System.getenv("LOBBY");
        return (configured == null || configured.isBlank()) ? "http://127.0.0.1:8080" : configured;
    }

    public static java.lang.String offer(java.lang.String book, java.lang.String text) {
        try {
            java.lang.String body = "book=" + book + "&text=" + java.net.URLEncoder.encode(text, java.nio.charset.StandardCharsets.UTF_8);
            java.net.http.HttpRequest request = java.net.http.HttpRequest.newBuilder(java.net.URI.create(base() + "/offer")).timeout(java.time.Duration.ofSeconds(5L)).header("Content-Type", "application/x-www-form-urlencoded").POST(java.net.http.HttpRequest.BodyPublishers.ofString(body)).build();
            return (java.lang.String) HTTP.send(request, java.net.http.HttpResponse.BodyHandlers.ofString()).body();
        } catch (java.lang.Exception e) {
            return "the lobby did not answer: " + e.getClass().getSimpleName();
        }
    }

    public static boolean open() {
        try {
            java.net.http.HttpRequest request = java.net.http.HttpRequest.newBuilder(java.net.URI.create(base() + "/door")).timeout(java.time.Duration.ofSeconds(5L)).GET().build();
            return "open".equals(((java.lang.String) HTTP.send(request, java.net.http.HttpResponse.BodyHandlers.ofString()).body()).trim());
        } catch (java.lang.Exception e) {
            return false;
        }
    }
}
