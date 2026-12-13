package ctf.blueshark.web;

/* loaded from: Shell.class */
public final class Shell {
    private static final java.util.regex.Pattern LINE = java.util.regex.Pattern.compile("[\\p{IsHan}A-Za-z0-9#._:/(),\\-]{1,80}");

    private Shell() {
    }

    public static java.lang.String submit(java.lang.String book, byte[] spoken) {
        if (spoken == null || spoken.length == 0 || spoken.length > 80) {
            return "the shell only carries one short line";
        }
        for (byte b : spoken) {
            if (b == 0 || b == 10 || b == 13) {
                return "the shell only carries one short line";
            }
        }
        java.lang.String text = new java.lang.String(spoken, java.nio.charset.StandardCharsets.UTF_8);
        if (!LINE.matcher(text).matches()) {
            return "the shell only carries one short line";
        }
        return ctf.blueshark.Lobby.offer(book, text);
    }
}
