package androidx.compose.ui.text;

import androidx.compose.ui.graphics.Brush;
import androidx.compose.ui.graphics.Color;
import androidx.compose.ui.graphics.Shadow;
import androidx.compose.ui.graphics.drawscope.DrawStyle;
import androidx.compose.ui.text.font.FontFamily;
import androidx.compose.ui.text.font.FontStyle;
import androidx.compose.ui.text.font.FontSynthesis;
import androidx.compose.ui.text.font.FontWeight;
import androidx.compose.ui.text.intl.LocaleList;
import androidx.compose.ui.text.style.BaselineShift;
import androidx.compose.ui.text.style.Hyphens;
import androidx.compose.ui.text.style.LineBreak;
import androidx.compose.ui.text.style.LineHeightStyle;
import androidx.compose.ui.text.style.TextAlign;
import androidx.compose.ui.text.style.TextDecoration;
import androidx.compose.ui.text.style.TextDirection;
import androidx.compose.ui.text.style.TextForegroundStyle;
import androidx.compose.ui.text.style.TextGeometricTransform;
import androidx.compose.ui.text.style.TextIndent;
import androidx.compose.ui.text.style.TextMotion;
import androidx.compose.ui.unit.TextUnit;
import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public final class TextStyle {
    public static final Companion Companion = new Companion(null);
    public static final TextStyle Default = new TextStyle(0, 0, null, null, null, null, null, 0, null, null, null, 0, null, null, null, 0, 0, 0, null, null, null, 0, 0, null, 16777215, null);
    public final ParagraphStyle paragraphStyle;
    public final PlatformTextStyle platformStyle;
    public final SpanStyle spanStyle;

    public /* synthetic */ TextStyle(long j, long j2, FontWeight fontWeight, FontStyle fontStyle, FontSynthesis fontSynthesis, FontFamily fontFamily, String str, long j3, BaselineShift baselineShift, TextGeometricTransform textGeometricTransform, LocaleList localeList, long j4, TextDecoration textDecoration, Shadow shadow, DrawStyle drawStyle, int i, int i2, long j5, TextIndent textIndent, PlatformTextStyle platformTextStyle, LineHeightStyle lineHeightStyle, int i3, int i4, TextMotion textMotion, DefaultConstructorMarker defaultConstructorMarker) {
        this(j, j2, fontWeight, fontStyle, fontSynthesis, fontFamily, str, j3, baselineShift, textGeometricTransform, localeList, j4, textDecoration, shadow, drawStyle, i, i2, j5, textIndent, platformTextStyle, lineHeightStyle, i3, i4, textMotion);
    }

    public TextStyle(SpanStyle spanStyle, ParagraphStyle paragraphStyle, PlatformTextStyle platformTextStyle) {
        this.spanStyle = spanStyle;
        this.paragraphStyle = paragraphStyle;
        this.platformStyle = platformTextStyle;
    }

    /* JADX WARN: Illegal instructions before constructor call */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public TextStyle(androidx.compose.ui.text.SpanStyle r3, androidx.compose.ui.text.ParagraphStyle r4) {
        /*
            r2 = this;
            r3.getPlatformStyle()
            r0 = 0
            androidx.compose.ui.text.PlatformParagraphStyle r1 = r4.getPlatformStyle()
            androidx.compose.ui.text.PlatformTextStyle r0 = androidx.compose.ui.text.TextStyleKt.access$createPlatformTextStyleInternal(r0, r1)
            r2.<init>(r3, r4, r0)
            return
        */
        throw new UnsupportedOperationException("Method not decompiled: androidx.compose.ui.text.TextStyle.<init>(androidx.compose.ui.text.SpanStyle, androidx.compose.ui.text.ParagraphStyle):void");
    }

    /* JADX WARN: Illegal instructions before constructor call */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public /* synthetic */ TextStyle(long r31, long r33, androidx.compose.ui.text.font.FontWeight r35, androidx.compose.ui.text.font.FontStyle r36, androidx.compose.ui.text.font.FontSynthesis r37, androidx.compose.ui.text.font.FontFamily r38, java.lang.String r39, long r40, androidx.compose.ui.text.style.BaselineShift r42, androidx.compose.ui.text.style.TextGeometricTransform r43, androidx.compose.ui.text.intl.LocaleList r44, long r45, androidx.compose.ui.text.style.TextDecoration r47, androidx.compose.ui.graphics.Shadow r48, androidx.compose.ui.graphics.drawscope.DrawStyle r49, int r50, int r51, long r52, androidx.compose.ui.text.style.TextIndent r54, androidx.compose.ui.text.PlatformTextStyle r55, androidx.compose.ui.text.style.LineHeightStyle r56, int r57, int r58, androidx.compose.ui.text.style.TextMotion r59, int r60, kotlin.jvm.internal.DefaultConstructorMarker r61) {
        /*
            Method dump skipped, instructions count: 321
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: androidx.compose.ui.text.TextStyle.<init>(long, long, androidx.compose.ui.text.font.FontWeight, androidx.compose.ui.text.font.FontStyle, androidx.compose.ui.text.font.FontSynthesis, androidx.compose.ui.text.font.FontFamily, java.lang.String, long, androidx.compose.ui.text.style.BaselineShift, androidx.compose.ui.text.style.TextGeometricTransform, androidx.compose.ui.text.intl.LocaleList, long, androidx.compose.ui.text.style.TextDecoration, androidx.compose.ui.graphics.Shadow, androidx.compose.ui.graphics.drawscope.DrawStyle, int, int, long, androidx.compose.ui.text.style.TextIndent, androidx.compose.ui.text.PlatformTextStyle, androidx.compose.ui.text.style.LineHeightStyle, int, int, androidx.compose.ui.text.style.TextMotion, int, kotlin.jvm.internal.DefaultConstructorMarker):void");
    }

    /* JADX WARN: 'this' call moved to the top of the method (can break code semantics) */
    public TextStyle(long j, long j2, FontWeight fontWeight, FontStyle fontStyle, FontSynthesis fontSynthesis, FontFamily fontFamily, String str, long j3, BaselineShift baselineShift, TextGeometricTransform textGeometricTransform, LocaleList localeList, long j4, TextDecoration textDecoration, Shadow shadow, DrawStyle drawStyle, int i, int i2, long j5, TextIndent textIndent, PlatformTextStyle platformTextStyle, LineHeightStyle lineHeightStyle, int i3, int i4, TextMotion textMotion) {
        this(new SpanStyle(j, j2, fontWeight, fontStyle, fontSynthesis, fontFamily, str, j3, baselineShift, textGeometricTransform, localeList, j4, textDecoration, shadow, (PlatformSpanStyle) null, drawStyle, (DefaultConstructorMarker) null), new ParagraphStyle(i, i2, j5, textIndent, platformTextStyle != null ? platformTextStyle.getParagraphStyle() : null, lineHeightStyle, i3, i4, textMotion, null), platformTextStyle);
        if (platformTextStyle != null) {
            platformTextStyle.getSpanStyle();
        }
    }

    public final SpanStyle toSpanStyle() {
        return this.spanStyle;
    }

    public final ParagraphStyle toParagraphStyle() {
        return this.paragraphStyle;
    }

    public final TextStyle merge(TextStyle textStyle) {
        return (textStyle == null || Intrinsics.areEqual(textStyle, Default)) ? this : new TextStyle(toSpanStyle().merge(textStyle.toSpanStyle()), toParagraphStyle().merge(textStyle.toParagraphStyle()));
    }

    /* renamed from: copy-p1EtxEg$default, reason: not valid java name */
    public static /* synthetic */ TextStyle m364copyp1EtxEg$default(TextStyle textStyle, long j, long j2, FontWeight fontWeight, FontStyle fontStyle, FontSynthesis fontSynthesis, FontFamily fontFamily, String str, long j3, BaselineShift baselineShift, TextGeometricTransform textGeometricTransform, LocaleList localeList, long j4, TextDecoration textDecoration, Shadow shadow, DrawStyle drawStyle, int i, int i2, long j5, TextIndent textIndent, PlatformTextStyle platformTextStyle, LineHeightStyle lineHeightStyle, int i3, int i4, TextMotion textMotion, int i5, Object obj) {
        FontStyle fontStyle2;
        FontSynthesis fontSynthesis2;
        BaselineShift baselineShift2;
        TextGeometricTransform textGeometricTransform2;
        LocaleList localeList2;
        TextDecoration textDecoration2;
        Shadow shadow2;
        DrawStyle drawStyle2;
        TextIndent textIndent2;
        TextMotion textMotion2;
        int i6;
        long m358getColor0d7_KjU = (i5 & 1) != 0 ? textStyle.spanStyle.m358getColor0d7_KjU() : j;
        long m359getFontSizeXSAIIZE = (i5 & 2) != 0 ? textStyle.spanStyle.m359getFontSizeXSAIIZE() : j2;
        FontWeight fontWeight2 = (i5 & 4) != 0 ? textStyle.spanStyle.getFontWeight() : fontWeight;
        if ((i5 & 8) != 0) {
            textStyle.spanStyle.m360getFontStyle4Lr2A7w();
            fontStyle2 = null;
        } else {
            fontStyle2 = fontStyle;
        }
        if ((i5 & 16) != 0) {
            textStyle.spanStyle.m361getFontSynthesisZQGJjVo();
            fontSynthesis2 = null;
        } else {
            fontSynthesis2 = fontSynthesis;
        }
        FontFamily fontFamily2 = (i5 & 32) != 0 ? textStyle.spanStyle.getFontFamily() : fontFamily;
        String fontFeatureSettings = (i5 & 64) != 0 ? textStyle.spanStyle.getFontFeatureSettings() : str;
        long m362getLetterSpacingXSAIIZE = (i5 & 128) != 0 ? textStyle.spanStyle.m362getLetterSpacingXSAIIZE() : j3;
        if ((i5 & 256) != 0) {
            textStyle.spanStyle.m357getBaselineShift5SSeXJ0();
            baselineShift2 = null;
        } else {
            baselineShift2 = baselineShift;
        }
        if ((i5 & 512) != 0) {
            textStyle.spanStyle.getTextGeometricTransform();
            textGeometricTransform2 = null;
        } else {
            textGeometricTransform2 = textGeometricTransform;
        }
        if ((i5 & 1024) != 0) {
            textStyle.spanStyle.getLocaleList();
            localeList2 = null;
        } else {
            localeList2 = localeList;
        }
        long j6 = m358getColor0d7_KjU;
        long m356getBackground0d7_KjU = (i5 & 2048) != 0 ? textStyle.spanStyle.m356getBackground0d7_KjU() : j4;
        if ((i5 & 4096) != 0) {
            textStyle.spanStyle.getTextDecoration();
            textDecoration2 = null;
        } else {
            textDecoration2 = textDecoration;
        }
        if ((i5 & 8192) != 0) {
            textStyle.spanStyle.getShadow();
            shadow2 = null;
        } else {
            shadow2 = shadow;
        }
        TextDecoration textDecoration3 = textDecoration2;
        if ((i5 & 16384) != 0) {
            textStyle.spanStyle.getDrawStyle();
            drawStyle2 = null;
        } else {
            drawStyle2 = drawStyle;
        }
        int m353getTextAligne0LSkKk = (i5 & 32768) != 0 ? textStyle.paragraphStyle.m353getTextAligne0LSkKk() : i;
        int m354getTextDirections_7Xco = (i5 & 65536) != 0 ? textStyle.paragraphStyle.m354getTextDirections_7Xco() : i2;
        long m352getLineHeightXSAIIZE = (i5 & 131072) != 0 ? textStyle.paragraphStyle.m352getLineHeightXSAIIZE() : j5;
        if ((i5 & 262144) != 0) {
            textStyle.paragraphStyle.getTextIndent();
            textIndent2 = null;
        } else {
            textIndent2 = textIndent;
        }
        TextIndent textIndent3 = textIndent2;
        PlatformTextStyle platformTextStyle2 = (i5 & 524288) != 0 ? textStyle.platformStyle : platformTextStyle;
        LineHeightStyle lineHeightStyle2 = (i5 & 1048576) != 0 ? textStyle.paragraphStyle.getLineHeightStyle() : lineHeightStyle;
        int m351getLineBreakrAG3T2k = (i5 & 2097152) != 0 ? textStyle.paragraphStyle.m351getLineBreakrAG3T2k() : i3;
        int m350getHyphensvmbZdU8 = (i5 & 4194304) != 0 ? textStyle.paragraphStyle.m350getHyphensvmbZdU8() : i4;
        if ((i5 & 8388608) != 0) {
            textStyle.paragraphStyle.getTextMotion();
            i6 = m350getHyphensvmbZdU8;
            textMotion2 = null;
        } else {
            textMotion2 = textMotion;
            i6 = m350getHyphensvmbZdU8;
        }
        return textStyle.m365copyp1EtxEg(j6, m359getFontSizeXSAIIZE, fontWeight2, fontStyle2, fontSynthesis2, fontFamily2, fontFeatureSettings, m362getLetterSpacingXSAIIZE, baselineShift2, textGeometricTransform2, localeList2, m356getBackground0d7_KjU, textDecoration3, shadow2, drawStyle2, m353getTextAligne0LSkKk, m354getTextDirections_7Xco, m352getLineHeightXSAIIZE, textIndent3, platformTextStyle2, lineHeightStyle2, m351getLineBreakrAG3T2k, i6, textMotion2);
    }

    /* renamed from: copy-p1EtxEg, reason: not valid java name */
    public final TextStyle m365copyp1EtxEg(long j, long j2, FontWeight fontWeight, FontStyle fontStyle, FontSynthesis fontSynthesis, FontFamily fontFamily, String str, long j3, BaselineShift baselineShift, TextGeometricTransform textGeometricTransform, LocaleList localeList, long j4, TextDecoration textDecoration, Shadow shadow, DrawStyle drawStyle, int i, int i2, long j5, TextIndent textIndent, PlatformTextStyle platformTextStyle, LineHeightStyle lineHeightStyle, int i3, int i4, TextMotion textMotion) {
        TextForegroundStyle m436from8_81llA;
        if (Color.m307equalsimpl0(j, this.spanStyle.m358getColor0d7_KjU())) {
            m436from8_81llA = this.spanStyle.getTextForegroundStyle$ui_text();
        } else {
            m436from8_81llA = TextForegroundStyle.Companion.m436from8_81llA(j);
        }
        TextForegroundStyle textForegroundStyle = m436from8_81llA;
        if (platformTextStyle != null) {
            platformTextStyle.getSpanStyle();
        }
        return new TextStyle(new SpanStyle(textForegroundStyle, j2, fontWeight, fontStyle, fontSynthesis, fontFamily, str, j3, baselineShift, textGeometricTransform, localeList, j4, textDecoration, shadow, (PlatformSpanStyle) null, drawStyle, (DefaultConstructorMarker) null), new ParagraphStyle(i, i2, j5, textIndent, platformTextStyle != null ? platformTextStyle.getParagraphStyle() : null, lineHeightStyle, i3, i4, textMotion, null), platformTextStyle);
    }

    public final Brush getBrush() {
        this.spanStyle.getBrush();
        return null;
    }

    /* renamed from: getColor-0d7_KjU, reason: not valid java name */
    public final long m368getColor0d7_KjU() {
        return this.spanStyle.m358getColor0d7_KjU();
    }

    public final float getAlpha() {
        return this.spanStyle.getAlpha();
    }

    /* renamed from: getFontSize-XSAIIZE, reason: not valid java name */
    public final long m369getFontSizeXSAIIZE() {
        return this.spanStyle.m359getFontSizeXSAIIZE();
    }

    public final FontWeight getFontWeight() {
        return this.spanStyle.getFontWeight();
    }

    /* renamed from: getFontStyle-4Lr2A7w, reason: not valid java name */
    public final FontStyle m370getFontStyle4Lr2A7w() {
        this.spanStyle.m360getFontStyle4Lr2A7w();
        return null;
    }

    /* renamed from: getFontSynthesis-ZQGJjVo, reason: not valid java name */
    public final FontSynthesis m371getFontSynthesisZQGJjVo() {
        this.spanStyle.m361getFontSynthesisZQGJjVo();
        return null;
    }

    public final FontFamily getFontFamily() {
        return this.spanStyle.getFontFamily();
    }

    public final String getFontFeatureSettings() {
        return this.spanStyle.getFontFeatureSettings();
    }

    /* renamed from: getLetterSpacing-XSAIIZE, reason: not valid java name */
    public final long m373getLetterSpacingXSAIIZE() {
        return this.spanStyle.m362getLetterSpacingXSAIIZE();
    }

    /* renamed from: getBaselineShift-5SSeXJ0, reason: not valid java name */
    public final BaselineShift m367getBaselineShift5SSeXJ0() {
        this.spanStyle.m357getBaselineShift5SSeXJ0();
        return null;
    }

    public final TextGeometricTransform getTextGeometricTransform() {
        this.spanStyle.getTextGeometricTransform();
        return null;
    }

    public final LocaleList getLocaleList() {
        this.spanStyle.getLocaleList();
        return null;
    }

    /* renamed from: getBackground-0d7_KjU, reason: not valid java name */
    public final long m366getBackground0d7_KjU() {
        return this.spanStyle.m356getBackground0d7_KjU();
    }

    public final TextDecoration getTextDecoration() {
        this.spanStyle.getTextDecoration();
        return null;
    }

    public final Shadow getShadow() {
        this.spanStyle.getShadow();
        return null;
    }

    public final DrawStyle getDrawStyle() {
        this.spanStyle.getDrawStyle();
        return null;
    }

    /* renamed from: getTextAlign-e0LSkKk, reason: not valid java name */
    public final int m376getTextAligne0LSkKk() {
        return this.paragraphStyle.m353getTextAligne0LSkKk();
    }

    /* renamed from: getTextDirection-s_7X-co, reason: not valid java name */
    public final int m377getTextDirections_7Xco() {
        return this.paragraphStyle.m354getTextDirections_7Xco();
    }

    /* renamed from: getLineHeight-XSAIIZE, reason: not valid java name */
    public final long m375getLineHeightXSAIIZE() {
        return this.paragraphStyle.m352getLineHeightXSAIIZE();
    }

    public final TextIndent getTextIndent() {
        this.paragraphStyle.getTextIndent();
        return null;
    }

    public final LineHeightStyle getLineHeightStyle() {
        return this.paragraphStyle.getLineHeightStyle();
    }

    /* renamed from: getHyphens-vmbZdU8, reason: not valid java name */
    public final int m372getHyphensvmbZdU8() {
        return this.paragraphStyle.m350getHyphensvmbZdU8();
    }

    /* renamed from: getLineBreak-rAG3T2k, reason: not valid java name */
    public final int m374getLineBreakrAG3T2k() {
        return this.paragraphStyle.m351getLineBreakrAG3T2k();
    }

    public final TextMotion getTextMotion() {
        this.paragraphStyle.getTextMotion();
        return null;
    }

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof TextStyle)) {
            return false;
        }
        TextStyle textStyle = (TextStyle) obj;
        return Intrinsics.areEqual(this.spanStyle, textStyle.spanStyle) && Intrinsics.areEqual(this.paragraphStyle, textStyle.paragraphStyle) && Intrinsics.areEqual(this.platformStyle, textStyle.platformStyle);
    }

    public int hashCode() {
        int hashCode = ((this.spanStyle.hashCode() * 31) + this.paragraphStyle.hashCode()) * 31;
        PlatformTextStyle platformTextStyle = this.platformStyle;
        return hashCode + (platformTextStyle != null ? platformTextStyle.hashCode() : 0);
    }

    public String toString() {
        StringBuilder sb = new StringBuilder("TextStyle(color=");
        sb.append((Object) Color.m314toStringimpl(m368getColor0d7_KjU()));
        sb.append(", brush=null, alpha=");
        getBrush();
        sb.append(getAlpha());
        sb.append(", fontSize=");
        sb.append((Object) TextUnit.m447toStringimpl(m369getFontSizeXSAIIZE()));
        sb.append(", fontWeight=");
        sb.append(getFontWeight());
        sb.append(", fontStyle=null, fontSynthesis=null, fontFamily=");
        m370getFontStyle4Lr2A7w();
        m371getFontSynthesisZQGJjVo();
        sb.append(getFontFamily());
        sb.append(", fontFeatureSettings=");
        sb.append(getFontFeatureSettings());
        sb.append(", letterSpacing=");
        sb.append((Object) TextUnit.m447toStringimpl(m373getLetterSpacingXSAIIZE()));
        sb.append(", baselineShift=null, textGeometricTransform=null, localeList=null, background=");
        m367getBaselineShift5SSeXJ0();
        getTextGeometricTransform();
        getLocaleList();
        sb.append((Object) Color.m314toStringimpl(m366getBackground0d7_KjU()));
        sb.append(", textDecoration=null, shadow=null, drawStyle=null, textAlign=");
        getTextDecoration();
        getShadow();
        getDrawStyle();
        sb.append((Object) TextAlign.m429toStringimpl(m376getTextAligne0LSkKk()));
        sb.append(", textDirection=");
        sb.append((Object) TextDirection.m434toStringimpl(m377getTextDirections_7Xco()));
        sb.append(", lineHeight=");
        sb.append((Object) TextUnit.m447toStringimpl(m375getLineHeightXSAIIZE()));
        sb.append(", textIndent=null, platformStyle=");
        getTextIndent();
        sb.append(this.platformStyle);
        sb.append(", lineHeightStyle=");
        sb.append(getLineHeightStyle());
        sb.append(", lineBreak=");
        sb.append((Object) LineBreak.m390toStringimpl(m374getLineBreakrAG3T2k()));
        sb.append(", hyphens=");
        sb.append((Object) Hyphens.m382toStringimpl(m372getHyphensvmbZdU8()));
        sb.append(", textMotion=null)");
        getTextMotion();
        return sb.toString();
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        public final TextStyle getDefault() {
            return TextStyle.Default;
        }
    }
}
