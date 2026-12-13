package ctf.blueshark;

/* loaded from: Shelf.class */
public final class Shelf {
    public static final java.lang.String[] BOOKS = {"cc", "random", "reflect"};
    public static final java.lang.String[] INSCRIPTIONS = {"FactoryTransformer#InstantiateFactory", "c3p0#PoolBackedDataSource", "IMPL_LOOKUP#staticFieldOffset"};
    private static final java.util.concurrent.ConcurrentHashMap<java.lang.String, java.lang.Boolean> SEEN = new java.util.concurrent.ConcurrentHashMap<>();

    private Shelf() {
    }

    public static synchronized java.lang.String offer(java.lang.String book, java.lang.String text) {
        if (book == null || text == null) {
            return "empty";
        }
        int idx = index(book);
        if (idx < 0) {
            return "unknown-book";
        }
        java.lang.String trimmed = text.trim();
        if (!INSCRIPTIONS[idx].equals(trimmed)) {
            return "the shelf does not recognize this inscription";
        }
        SEEN.putIfAbsent(book, java.lang.Boolean.TRUE);
        return already();
    }

    private static java.lang.String already() {
        if (!open()) {
            java.lang.StringBuilder missing = new java.lang.StringBuilder("accepted. still dark:");
            for (java.lang.String book : BOOKS) {
                if (!java.lang.Boolean.TRUE.equals(SEEN.get(book))) {
                    missing.append(' ').append(book);
                }
            }
            return missing.toString();
        }
        return "the hidden door is open";
    }

    public static boolean open() {
        for (java.lang.String book : BOOKS) {
            if (!java.lang.Boolean.TRUE.equals(SEEN.get(book))) {
                return false;
            }
        }
        return true;
    }

    public static java.lang.String flag() {
        if (!open()) {
            return "";
        }
        try {
            java.lang.String path = java.lang.System.getenv("FLAG");
            return java.nio.file.Files.readString(java.nio.file.Path.of((path == null || path.isBlank()) ? "/flag" : path, new java.lang.String[0]), java.nio.charset.StandardCharsets.UTF_8).trim();
        } catch (java.io.IOException e) {
            return "";
        }
    }

    public static java.util.Map<java.lang.String, java.lang.Boolean> progress() {
        java.util.Map<java.lang.String, java.lang.Boolean> out = new java.util.LinkedHashMap<>();
        for (java.lang.String book : BOOKS) {
            out.put(book, java.lang.Boolean.valueOf(java.lang.Boolean.TRUE.equals(SEEN.get(book))));
        }
        return out;
    }

    private static int index(java.lang.String book) {
        for (int i = 0; i < BOOKS.length; i++) {
            if (BOOKS[i].equals(book)) {
                return i;
            }
        }
        return -1;
    }
}
