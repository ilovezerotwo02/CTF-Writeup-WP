package defpackage;

import android.content.res.AssetManager;
import android.os.Build;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.Serializable;
import java.util.concurrent.Executor;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class p4 {
    public final Executor a;
    public final kd b;
    public final byte[] c;
    public final File d;
    public final String e;
    public boolean f = false;
    public q4[] g;
    public byte[] h;

    public p4(AssetManager assetManager, Executor executor, kd kdVar, String str, File file) {
        this.a = executor;
        this.b = kdVar;
        this.e = str;
        this.d = file;
        int i = Build.VERSION.SDK_INT;
        byte[] bArr = null;
        if (i <= 34) {
            switch (i) {
                case 24:
                case 25:
                    bArr = dh.j;
                    break;
                case 26:
                    bArr = dh.i;
                    break;
                case 27:
                    bArr = dh.h;
                    break;
                case 28:
                case 29:
                case 30:
                    bArr = dh.g;
                    break;
                case 31:
                case 32:
                case 33:
                case 34:
                    bArr = dh.f;
                    break;
            }
        }
        this.c = bArr;
    }

    public final FileInputStream a(AssetManager assetManager, String str) {
        try {
            return assetManager.openFd(str).createInputStream();
        } catch (FileNotFoundException e) {
            String message = e.getMessage();
            if (message == null || !message.contains("compressed")) {
                return null;
            }
            this.b.c();
            return null;
        }
    }

    public final void b(final int i, final Serializable serializable) {
        this.a.execute(new Runnable() { // from class: o4
            @Override // java.lang.Runnable
            public final void run() {
                p4.this.b.k(i, serializable);
            }
        });
    }
}
