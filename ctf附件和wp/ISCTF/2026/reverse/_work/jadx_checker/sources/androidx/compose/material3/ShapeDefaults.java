package androidx.compose.material3;

import androidx.compose.foundation.shape.CornerBasedShape;
import androidx.compose.foundation.shape.CornerSize;
import androidx.compose.foundation.shape.CornerSizeKt;
import androidx.compose.material3.tokens.ShapeTokens;

/* loaded from: classes.dex */
public final class ShapeDefaults {
    public static final CornerSize CornerExtraExtraLarge;
    public static final CornerSize CornerExtraLarge;
    public static final CornerSize CornerExtraLargeIncreased;
    public static final CornerSize CornerExtraSmall;
    public static final CornerSize CornerFull;
    public static final CornerSize CornerLarge;
    public static final CornerSize CornerLargeIncreased;
    public static final CornerSize CornerMedium;
    public static final CornerSize CornerNone;
    public static final CornerSize CornerSmall;
    public static final CornerBasedShape ExtraExtraLarge;
    public static final CornerBasedShape ExtraLarge;
    public static final CornerBasedShape ExtraLargeIncreased;
    public static final CornerBasedShape ExtraSmall;
    public static final ShapeDefaults INSTANCE = new ShapeDefaults();
    public static final CornerBasedShape Large;
    public static final CornerBasedShape LargeIncreased;
    public static final CornerBasedShape Medium;
    public static final CornerBasedShape Small;

    static {
        ShapeTokens shapeTokens = ShapeTokens.INSTANCE;
        ExtraSmall = shapeTokens.getCornerExtraSmall();
        Small = shapeTokens.getCornerSmall();
        Medium = shapeTokens.getCornerMedium();
        Large = shapeTokens.getCornerLarge();
        LargeIncreased = shapeTokens.getCornerLargeIncreased();
        ExtraLarge = shapeTokens.getCornerExtraLarge();
        ExtraLargeIncreased = shapeTokens.getCornerExtraLargeIncreased();
        ExtraExtraLarge = shapeTokens.getCornerExtraExtraLarge();
        CornerNone = shapeTokens.getCornerValueNone();
        CornerExtraSmall = shapeTokens.getCornerValueExtraSmall();
        CornerSmall = shapeTokens.getCornerValueSmall();
        CornerMedium = shapeTokens.getCornerValueMedium();
        CornerLarge = shapeTokens.getCornerValueLarge();
        CornerLargeIncreased = shapeTokens.getCornerValueLargeIncreased();
        CornerExtraLarge = shapeTokens.getCornerValueExtraLarge();
        CornerExtraLargeIncreased = shapeTokens.getCornerValueExtraLargeIncreased();
        CornerExtraExtraLarge = shapeTokens.getCornerValueExtraExtraLarge();
        CornerFull = CornerSizeKt.CornerSize(100);
    }

    public final CornerBasedShape getExtraSmall() {
        return ExtraSmall;
    }

    public final CornerBasedShape getSmall() {
        return Small;
    }

    public final CornerBasedShape getMedium() {
        return Medium;
    }

    public final CornerBasedShape getLarge() {
        return Large;
    }

    public final CornerBasedShape getLargeIncreased$material3() {
        return LargeIncreased;
    }

    public final CornerBasedShape getExtraLarge() {
        return ExtraLarge;
    }

    public final CornerBasedShape getExtraLargeIncreased$material3() {
        return ExtraLargeIncreased;
    }

    public final CornerBasedShape getExtraExtraLarge$material3() {
        return ExtraExtraLarge;
    }
}
