package ctf.blueshark.book;

/* loaded from: SerialKiller.class */
public final class SerialKiller extends java.io.ObjectInputStream {
    private static final java.util.regex.Pattern[] BLACKLIST = {java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections\\.Transformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections\\.functors\\.InvokerTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections\\.functors\\.ChainedTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections\\.functors\\.ConstantTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections\\.functors\\.InstantiateTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections4\\.functors\\.InvokerTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections4\\.functors\\.ChainedTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections4\\.functors\\.ConstantTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections4\\.functors\\.InstantiateTransformer$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections4\\.comparators\\.TransformingComparator$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.collections\\.functors\\.InvokerTransformer"), java.util.regex.Pattern.compile("com\\.sun\\.org\\.apache\\.xalan\\.internal\\.xsltc\\.trax\\.TemplatesImpl$"), java.util.regex.Pattern.compile("org\\.apache\\.commons\\.beanutils\\.BeanComparator$")};

    public SerialKiller(java.io.InputStream in) throws java.io.IOException {
        super(in);
    }

    public static java.lang.Object deserialize(byte[] payload) throws java.io.IOException, java.lang.ClassNotFoundException {
        if (payload == null || payload.length == 0 || payload.length > 1000000) {
            throw new java.io.IOException("payload");
        }
        ctf.blueshark.book.SerialKiller in = new ctf.blueshark.book.SerialKiller(new java.io.ByteArrayInputStream(payload));
        try {
            java.lang.Object readObject = in.readObject();
            in.close();
            return readObject;
        } catch (java.lang.Throwable th) {
            try {
                in.close();
            } catch (java.lang.Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }

    @Override // java.io.ObjectInputStream
    protected java.lang.Class<?> resolveClass(java.io.ObjectStreamClass desc) throws java.io.IOException, java.lang.ClassNotFoundException {
        java.lang.String name = desc.getName();
        for (java.util.regex.Pattern pattern : BLACKLIST) {
            if (pattern.matcher(name).find()) {
                throw new java.io.IOException("blocked " + name);
            }
        }
        return super.resolveClass(desc);
    }
}
