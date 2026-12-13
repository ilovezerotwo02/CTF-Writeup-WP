package com.Byte.flag_checker.check;

import android.content.Context;
import android.os.Debug;

/* loaded from: classes.dex */
public final class DebugChecker {
    private DebugChecker() {
    }

    public static int check_debuggable() {
        return (Debug.isDebuggerConnected() || Debug.waitingForDebugger()) ? 1 : 0;
    }

    public static int check_debuggable(Context context) {
        if (check_debuggable() == 1) {
            return 1;
        }
        return (context == null || (context.getApplicationInfo().flags & 2) == 0) ? 0 : 1;
    }
}
