package defpackage;

import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.os.Build;
import java.util.HashMap;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class fd {
    public final PackageManager a;
    public r6 b;
    public HashMap c;
    public final HashMap d = new HashMap();

    public fd(p0 p0Var) {
        this.a = (PackageManager) p0Var.d;
        p0Var.e = this;
    }

    public final void a(String str, String str2, boolean z, vb vbVar) {
        if (this.b == null) {
            vbVar.a("error", "Plugin not bound to an Activity", null);
            return;
        }
        HashMap hashMap = this.c;
        if (hashMap == null) {
            vbVar.a("error", "Can not process text actions before calling queryTextActions", null);
            return;
        }
        ResolveInfo resolveInfo = (ResolveInfo) hashMap.get(str);
        if (resolveInfo == null) {
            vbVar.a("error", "Text processing activity not found", null);
            return;
        }
        int hashCode = vbVar.hashCode();
        this.d.put(Integer.valueOf(hashCode), vbVar);
        Intent intent = new Intent();
        ActivityInfo activityInfo = resolveInfo.activityInfo;
        intent.setClassName(activityInfo.packageName, activityInfo.name);
        intent.setAction("android.intent.action.PROCESS_TEXT");
        intent.setType("text/plain");
        intent.putExtra("android.intent.extra.PROCESS_TEXT", str2);
        intent.putExtra("android.intent.extra.PROCESS_TEXT_READONLY", z);
        this.b.a.startActivityForResult(intent, hashCode);
    }

    public final HashMap b() {
        List<ResolveInfo> queryIntentActivities;
        PackageManager.ResolveInfoFlags of;
        HashMap hashMap = this.c;
        PackageManager packageManager = this.a;
        if (hashMap == null) {
            this.c = new HashMap();
            Intent type = new Intent().setAction("android.intent.action.PROCESS_TEXT").setType("text/plain");
            if (Build.VERSION.SDK_INT >= 33) {
                of = PackageManager.ResolveInfoFlags.of(0L);
                queryIntentActivities = packageManager.queryIntentActivities(type, of);
            } else {
                queryIntentActivities = packageManager.queryIntentActivities(type, 0);
            }
            for (ResolveInfo resolveInfo : queryIntentActivities) {
                this.c.put(resolveInfo.activityInfo.name, resolveInfo);
            }
        }
        HashMap hashMap2 = new HashMap();
        for (String str : this.c.keySet()) {
            hashMap2.put(str, ((ResolveInfo) this.c.get(str)).loadLabel(packageManager).toString());
        }
        return hashMap2;
    }
}
