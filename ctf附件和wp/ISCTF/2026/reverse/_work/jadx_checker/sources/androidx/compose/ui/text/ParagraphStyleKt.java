package androidx.compose.ui.text;

import androidx.compose.ui.unit.TextUnit;

/* loaded from: classes.dex */
public abstract class ParagraphStyleKt {
    public static final long DefaultLineHeight = TextUnit.Companion.m448getUnspecifiedXSAIIZE();

    /* JADX WARN: Code restructure failed: missing block: B:37:0x0042, code lost:
    
        if (androidx.compose.ui.unit.TextUnit.m442equalsimpl0(r13, r22.m352getLineHeightXSAIIZE()) != false) goto L17;
     */
    /* renamed from: fastMerge-j5T8yCg, reason: not valid java name */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public static final androidx.compose.ui.text.ParagraphStyle m355fastMergej5T8yCg(androidx.compose.ui.text.ParagraphStyle r22, int r23, int r24, long r25, androidx.compose.ui.text.style.TextIndent r27, androidx.compose.ui.text.PlatformParagraphStyle r28, androidx.compose.ui.text.style.LineHeightStyle r29, int r30, int r31, androidx.compose.ui.text.style.TextMotion r32) {
        /*
            Method dump skipped, instructions count: 287
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: androidx.compose.ui.text.ParagraphStyleKt.m355fastMergej5T8yCg(androidx.compose.ui.text.ParagraphStyle, int, int, long, androidx.compose.ui.text.style.TextIndent, androidx.compose.ui.text.PlatformParagraphStyle, androidx.compose.ui.text.style.LineHeightStyle, int, int, androidx.compose.ui.text.style.TextMotion):androidx.compose.ui.text.ParagraphStyle");
    }

    public static final PlatformParagraphStyle mergePlatformStyle(ParagraphStyle paragraphStyle, PlatformParagraphStyle platformParagraphStyle) {
        if (paragraphStyle.getPlatformStyle() == null) {
            return platformParagraphStyle;
        }
        if (platformParagraphStyle == null) {
            return paragraphStyle.getPlatformStyle();
        }
        return paragraphStyle.getPlatformStyle().merge(platformParagraphStyle);
    }
}
