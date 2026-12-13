package androidx.compose.ui.text;

import androidx.compose.ui.text.internal.InlineClassHelperKt;
import androidx.compose.ui.text.style.Hyphens;
import androidx.compose.ui.text.style.LineBreak;
import androidx.compose.ui.text.style.LineHeightStyle;
import androidx.compose.ui.text.style.TextAlign;
import androidx.compose.ui.text.style.TextDirection;
import androidx.compose.ui.text.style.TextIndent;
import androidx.compose.ui.text.style.TextMotion;
import androidx.compose.ui.unit.TextUnit;
import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public final class ParagraphStyle {
    public final int hyphens;
    public final int lineBreak;
    public final long lineHeight;
    public final LineHeightStyle lineHeightStyle;
    public final PlatformParagraphStyle platformStyle;
    public final int textAlign;
    public final int textDirection;

    public /* synthetic */ ParagraphStyle(int i, int i2, long j, TextIndent textIndent, PlatformParagraphStyle platformParagraphStyle, LineHeightStyle lineHeightStyle, int i3, int i4, TextMotion textMotion, DefaultConstructorMarker defaultConstructorMarker) {
        this(i, i2, j, textIndent, platformParagraphStyle, lineHeightStyle, i3, i4, textMotion);
    }

    public final TextIndent getTextIndent() {
        return null;
    }

    public final TextMotion getTextMotion() {
        return null;
    }

    public ParagraphStyle(int i, int i2, long j, TextIndent textIndent, PlatformParagraphStyle platformParagraphStyle, LineHeightStyle lineHeightStyle, int i3, int i4, TextMotion textMotion) {
        this.textAlign = i;
        this.textDirection = i2;
        this.lineHeight = j;
        this.platformStyle = platformParagraphStyle;
        this.lineHeightStyle = lineHeightStyle;
        this.lineBreak = i3;
        this.hyphens = i4;
        if (TextUnit.m442equalsimpl0(j, TextUnit.Companion.m448getUnspecifiedXSAIIZE())) {
            return;
        }
        if (TextUnit.m445getValueimpl(j) >= 0.0f) {
            return;
        }
        InlineClassHelperKt.throwIllegalStateException("lineHeight can't be negative (" + TextUnit.m445getValueimpl(j) + ')');
    }

    /* renamed from: getTextAlign-e0LSkKk, reason: not valid java name */
    public final int m353getTextAligne0LSkKk() {
        return this.textAlign;
    }

    /* renamed from: getTextDirection-s_7X-co, reason: not valid java name */
    public final int m354getTextDirections_7Xco() {
        return this.textDirection;
    }

    /* renamed from: getLineHeight-XSAIIZE, reason: not valid java name */
    public final long m352getLineHeightXSAIIZE() {
        return this.lineHeight;
    }

    public final PlatformParagraphStyle getPlatformStyle() {
        return this.platformStyle;
    }

    public final LineHeightStyle getLineHeightStyle() {
        return this.lineHeightStyle;
    }

    /* renamed from: getLineBreak-rAG3T2k, reason: not valid java name */
    public final int m351getLineBreakrAG3T2k() {
        return this.lineBreak;
    }

    /* renamed from: getHyphens-vmbZdU8, reason: not valid java name */
    public final int m350getHyphensvmbZdU8() {
        return this.hyphens;
    }

    public final ParagraphStyle merge(ParagraphStyle paragraphStyle) {
        return paragraphStyle == null ? this : ParagraphStyleKt.m355fastMergej5T8yCg(this, paragraphStyle.textAlign, paragraphStyle.textDirection, paragraphStyle.lineHeight, null, paragraphStyle.platformStyle, paragraphStyle.lineHeightStyle, paragraphStyle.lineBreak, paragraphStyle.hyphens, null);
    }

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof ParagraphStyle)) {
            return false;
        }
        ParagraphStyle paragraphStyle = (ParagraphStyle) obj;
        return TextAlign.m427equalsimpl0(this.textAlign, paragraphStyle.textAlign) && TextDirection.m432equalsimpl0(this.textDirection, paragraphStyle.textDirection) && TextUnit.m442equalsimpl0(this.lineHeight, paragraphStyle.lineHeight) && Intrinsics.areEqual(null, null) && Intrinsics.areEqual(this.platformStyle, paragraphStyle.platformStyle) && Intrinsics.areEqual(this.lineHeightStyle, paragraphStyle.lineHeightStyle) && LineBreak.m385equalsimpl0(this.lineBreak, paragraphStyle.lineBreak) && Hyphens.m380equalsimpl0(this.hyphens, paragraphStyle.hyphens) && Intrinsics.areEqual(null, null);
    }

    public int hashCode() {
        int m428hashCodeimpl = ((((TextAlign.m428hashCodeimpl(this.textAlign) * 31) + TextDirection.m433hashCodeimpl(this.textDirection)) * 31) + TextUnit.m446hashCodeimpl(this.lineHeight)) * 961;
        PlatformParagraphStyle platformParagraphStyle = this.platformStyle;
        int hashCode = (m428hashCodeimpl + (platformParagraphStyle != null ? platformParagraphStyle.hashCode() : 0)) * 31;
        LineHeightStyle lineHeightStyle = this.lineHeightStyle;
        return (((((hashCode + (lineHeightStyle != null ? lineHeightStyle.hashCode() : 0)) * 31) + LineBreak.m389hashCodeimpl(this.lineBreak)) * 31) + Hyphens.m381hashCodeimpl(this.hyphens)) * 31;
    }

    public String toString() {
        return "ParagraphStyle(textAlign=" + ((Object) TextAlign.m429toStringimpl(this.textAlign)) + ", textDirection=" + ((Object) TextDirection.m434toStringimpl(this.textDirection)) + ", lineHeight=" + ((Object) TextUnit.m447toStringimpl(this.lineHeight)) + ", textIndent=null, platformStyle=" + this.platformStyle + ", lineHeightStyle=" + this.lineHeightStyle + ", lineBreak=" + ((Object) LineBreak.m390toStringimpl(this.lineBreak)) + ", hyphens=" + ((Object) Hyphens.m382toStringimpl(this.hyphens)) + ", textMotion=null)";
    }
}
