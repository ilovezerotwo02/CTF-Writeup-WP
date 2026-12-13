package cn.blueshark.dial;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/* loaded from: classes.dex */
public final class MainActivity extends Activity {
    TextView status;

    /* renamed from: lambda$onCreate$0$cn-blueshark-dial-MainActivity, reason: not valid java name */
    /* synthetic */ void m0lambda$onCreate$0$cnbluesharkdialMainActivity(View view) {
        sync();
    }

    @Override // android.app.Activity
    public void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        Host.context = this;
        LinearLayout linearLayout = new LinearLayout(this);
        linearLayout.setOrientation(1);
        linearLayout.setPadding(24, 24, 24, 24);
        TextView textView = new TextView(this);
        this.status = textView;
        textView.setText("拨号备份 · 离线维护客户端");
        linearLayout.addView(this.status);
        Button button = new Button(this);
        button.setText("同步备份");
        linearLayout.addView(button);
        button.setOnClickListener(new View.OnClickListener() { // from class: cn.blueshark.dial.MainActivity$$ExternalSyntheticLambda0
            @Override // android.view.View.OnClickListener
            public final void onClick(View view) {
                MainActivity.this.m0lambda$onCreate$0$cnbluesharkdialMainActivity(view);
            }
        });
        setContentView(linearLayout);
        try {
            if (!Integrity.check(this)) {
                throw new Exception();
            }
            Host.diagnostic = Host.read("diagnostic_trace.bin");
        } catch (Throwable unused) {
            this.status.setText("资源校验失败");
            button.setEnabled(false);
        }
    }

    void sync() {
        ZipEntry nextEntry;
        ByteArrayOutputStream byteArrayOutputStream;
        try {
            File file = new File(getExternalFilesDir(null), "sync/cache/update.bin");
            HashMap hashMap = new HashMap();
            ZipInputStream zipInputStream = new ZipInputStream(new FileInputStream(file));
            do {
                try {
                    nextEntry = zipInputStream.getNextEntry();
                    if (nextEntry == null) {
                        zipInputStream.close();
                        byte[] bArr = (byte[]) hashMap.get("patch.lua");
                        byte[] bArr2 = (byte[]) hashMap.get("update.txt");
                        if (bArr == null || bArr2 == null || hashMap.size() != 2) {
                            throw new IOException();
                        }
                        if (!new String(bArr2, "US-ASCII").trim().equals("D6UPD1:" + Integrity.hex(MessageDigest.getInstance("SHA-256").digest(bArr)))) {
                            throw new SecurityException();
                        }
                        this.status.setText(Bridge.eval(new String(bArr, "UTF-8")));
                        return;
                    }
                    byteArrayOutputStream = new ByteArrayOutputStream();
                    byte[] bArr3 = new byte[1024];
                    int i = 0;
                    while (true) {
                        int read = zipInputStream.read(bArr3);
                        if (read == -1) {
                            break;
                        }
                        i += read;
                        if (i > 1048576) {
                            throw new IOException();
                        }
                        byteArrayOutputStream.write(bArr3, 0, read);
                    }
                } finally {
                }
            } while (hashMap.put(nextEntry.getName(), byteArrayOutputStream.toByteArray()) == null);
            throw new IOException();
        } catch (Throwable unused) {
            this.status.setText("同步失败");
        }
    }
}
