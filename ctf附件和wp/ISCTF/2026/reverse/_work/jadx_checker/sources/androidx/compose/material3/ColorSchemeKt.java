package androidx.compose.material3;

import androidx.compose.material3.tokens.ColorDarkTokens;
import androidx.compose.material3.tokens.ColorLightTokens;
import androidx.compose.runtime.CompositionLocalKt;
import androidx.compose.runtime.ProvidableCompositionLocal;
import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class ColorSchemeKt {
    public static final ProvidableCompositionLocal LocalColorScheme = CompositionLocalKt.staticCompositionLocalOf(new Function0() { // from class: androidx.compose.material3.ColorSchemeKt$$ExternalSyntheticLambda0
        @Override // kotlin.jvm.functions.Function0
        public final Object invoke() {
            ColorScheme m19lightColorScheme_VG5OTI$default;
            m19lightColorScheme_VG5OTI$default = ColorSchemeKt.m19lightColorScheme_VG5OTI$default(0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, 0L, -1, 65535, null);
            return m19lightColorScheme_VG5OTI$default;
        }
    });
    public static final ProvidableCompositionLocal LocalTonalElevationEnabled = CompositionLocalKt.staticCompositionLocalOf(new Function0() { // from class: androidx.compose.material3.ColorSchemeKt$$ExternalSyntheticLambda1
        @Override // kotlin.jvm.functions.Function0
        public final Object invoke() {
            return Boolean.valueOf(ColorSchemeKt.m14$r8$lambda$WTrqdW8n7n4AOvyq0V0sKKUblo());
        }
    });

    /* renamed from: lightColorScheme-_VG5OTI$default, reason: not valid java name */
    public static /* synthetic */ ColorScheme m19lightColorScheme_VG5OTI$default(long j, long j2, long j3, long j4, long j5, long j6, long j7, long j8, long j9, long j10, long j11, long j12, long j13, long j14, long j15, long j16, long j17, long j18, long j19, long j20, long j21, long j22, long j23, long j24, long j25, long j26, long j27, long j28, long j29, long j30, long j31, long j32, long j33, long j34, long j35, long j36, long j37, long j38, long j39, long j40, long j41, long j42, long j43, long j44, long j45, long j46, long j47, long j48, int i, int i2, Object obj) {
        long m138getPrimary0d7_KjU = (i & 1) != 0 ? ColorLightTokens.INSTANCE.m138getPrimary0d7_KjU() : j;
        long m122getOnPrimary0d7_KjU = (i & 2) != 0 ? ColorLightTokens.INSTANCE.m122getOnPrimary0d7_KjU() : j2;
        long m139getPrimaryContainer0d7_KjU = (i & 4) != 0 ? ColorLightTokens.INSTANCE.m139getPrimaryContainer0d7_KjU() : j3;
        long m123getOnPrimaryContainer0d7_KjU = (i & 8) != 0 ? ColorLightTokens.INSTANCE.m123getOnPrimaryContainer0d7_KjU() : j4;
        long m117getInversePrimary0d7_KjU = (i & 16) != 0 ? ColorLightTokens.INSTANCE.m117getInversePrimary0d7_KjU() : j5;
        long m143getSecondary0d7_KjU = (i & 32) != 0 ? ColorLightTokens.INSTANCE.m143getSecondary0d7_KjU() : j6;
        long m126getOnSecondary0d7_KjU = (i & 64) != 0 ? ColorLightTokens.INSTANCE.m126getOnSecondary0d7_KjU() : j7;
        long j49 = m138getPrimary0d7_KjU;
        long m144getSecondaryContainer0d7_KjU = (i & 128) != 0 ? ColorLightTokens.INSTANCE.m144getSecondaryContainer0d7_KjU() : j8;
        long m127getOnSecondaryContainer0d7_KjU = (i & 256) != 0 ? ColorLightTokens.INSTANCE.m127getOnSecondaryContainer0d7_KjU() : j9;
        long m156getTertiary0d7_KjU = (i & 512) != 0 ? ColorLightTokens.INSTANCE.m156getTertiary0d7_KjU() : j10;
        long m132getOnTertiary0d7_KjU = (i & 1024) != 0 ? ColorLightTokens.INSTANCE.m132getOnTertiary0d7_KjU() : j11;
        long m157getTertiaryContainer0d7_KjU = (i & 2048) != 0 ? ColorLightTokens.INSTANCE.m157getTertiaryContainer0d7_KjU() : j12;
        long m133getOnTertiaryContainer0d7_KjU = (i & 4096) != 0 ? ColorLightTokens.INSTANCE.m133getOnTertiaryContainer0d7_KjU() : j13;
        long m113getBackground0d7_KjU = (i & 8192) != 0 ? ColorLightTokens.INSTANCE.m113getBackground0d7_KjU() : j14;
        long m119getOnBackground0d7_KjU = (i & 16384) != 0 ? ColorLightTokens.INSTANCE.m119getOnBackground0d7_KjU() : j15;
        long m147getSurface0d7_KjU = (i & 32768) != 0 ? ColorLightTokens.INSTANCE.m147getSurface0d7_KjU() : j16;
        long m130getOnSurface0d7_KjU = (i & 65536) != 0 ? ColorLightTokens.INSTANCE.m130getOnSurface0d7_KjU() : j17;
        long m155getSurfaceVariant0d7_KjU = (i & 131072) != 0 ? ColorLightTokens.INSTANCE.m155getSurfaceVariant0d7_KjU() : j18;
        long m131getOnSurfaceVariant0d7_KjU = (i & 262144) != 0 ? ColorLightTokens.INSTANCE.m131getOnSurfaceVariant0d7_KjU() : j19;
        long j50 = (i & 524288) != 0 ? j49 : j20;
        long m118getInverseSurface0d7_KjU = (i & 1048576) != 0 ? ColorLightTokens.INSTANCE.m118getInverseSurface0d7_KjU() : j21;
        long m116getInverseOnSurface0d7_KjU = (i & 2097152) != 0 ? ColorLightTokens.INSTANCE.m116getInverseOnSurface0d7_KjU() : j22;
        long m114getError0d7_KjU = (i & 4194304) != 0 ? ColorLightTokens.INSTANCE.m114getError0d7_KjU() : j23;
        long m120getOnError0d7_KjU = (i & 8388608) != 0 ? ColorLightTokens.INSTANCE.m120getOnError0d7_KjU() : j24;
        long m115getErrorContainer0d7_KjU = (i & 16777216) != 0 ? ColorLightTokens.INSTANCE.m115getErrorContainer0d7_KjU() : j25;
        long m121getOnErrorContainer0d7_KjU = (i & 33554432) != 0 ? ColorLightTokens.INSTANCE.m121getOnErrorContainer0d7_KjU() : j26;
        long m136getOutline0d7_KjU = (i & 67108864) != 0 ? ColorLightTokens.INSTANCE.m136getOutline0d7_KjU() : j27;
        long m137getOutlineVariant0d7_KjU = (i & 134217728) != 0 ? ColorLightTokens.INSTANCE.m137getOutlineVariant0d7_KjU() : j28;
        long m142getScrim0d7_KjU = (i & 268435456) != 0 ? ColorLightTokens.INSTANCE.m142getScrim0d7_KjU() : j29;
        long m148getSurfaceBright0d7_KjU = (i & 536870912) != 0 ? ColorLightTokens.INSTANCE.m148getSurfaceBright0d7_KjU() : j30;
        long m149getSurfaceContainer0d7_KjU = (i & 1073741824) != 0 ? ColorLightTokens.INSTANCE.m149getSurfaceContainer0d7_KjU() : j31;
        long m150getSurfaceContainerHigh0d7_KjU = (i & Integer.MIN_VALUE) != 0 ? ColorLightTokens.INSTANCE.m150getSurfaceContainerHigh0d7_KjU() : j32;
        long m151getSurfaceContainerHighest0d7_KjU = (i2 & 1) != 0 ? ColorLightTokens.INSTANCE.m151getSurfaceContainerHighest0d7_KjU() : j33;
        long m152getSurfaceContainerLow0d7_KjU = (i2 & 2) != 0 ? ColorLightTokens.INSTANCE.m152getSurfaceContainerLow0d7_KjU() : j34;
        long m153getSurfaceContainerLowest0d7_KjU = (i2 & 4) != 0 ? ColorLightTokens.INSTANCE.m153getSurfaceContainerLowest0d7_KjU() : j35;
        long m154getSurfaceDim0d7_KjU = (i2 & 8) != 0 ? ColorLightTokens.INSTANCE.m154getSurfaceDim0d7_KjU() : j36;
        long m140getPrimaryFixed0d7_KjU = (i2 & 16) != 0 ? ColorLightTokens.INSTANCE.m140getPrimaryFixed0d7_KjU() : j37;
        long m141getPrimaryFixedDim0d7_KjU = (i2 & 32) != 0 ? ColorLightTokens.INSTANCE.m141getPrimaryFixedDim0d7_KjU() : j38;
        long m124getOnPrimaryFixed0d7_KjU = (i2 & 64) != 0 ? ColorLightTokens.INSTANCE.m124getOnPrimaryFixed0d7_KjU() : j39;
        long m125getOnPrimaryFixedVariant0d7_KjU = (i2 & 128) != 0 ? ColorLightTokens.INSTANCE.m125getOnPrimaryFixedVariant0d7_KjU() : j40;
        long m145getSecondaryFixed0d7_KjU = (i2 & 256) != 0 ? ColorLightTokens.INSTANCE.m145getSecondaryFixed0d7_KjU() : j41;
        long m146getSecondaryFixedDim0d7_KjU = (i2 & 512) != 0 ? ColorLightTokens.INSTANCE.m146getSecondaryFixedDim0d7_KjU() : j42;
        long m128getOnSecondaryFixed0d7_KjU = (i2 & 1024) != 0 ? ColorLightTokens.INSTANCE.m128getOnSecondaryFixed0d7_KjU() : j43;
        long m129getOnSecondaryFixedVariant0d7_KjU = (i2 & 2048) != 0 ? ColorLightTokens.INSTANCE.m129getOnSecondaryFixedVariant0d7_KjU() : j44;
        long m158getTertiaryFixed0d7_KjU = (i2 & 4096) != 0 ? ColorLightTokens.INSTANCE.m158getTertiaryFixed0d7_KjU() : j45;
        long m159getTertiaryFixedDim0d7_KjU = (i2 & 8192) != 0 ? ColorLightTokens.INSTANCE.m159getTertiaryFixedDim0d7_KjU() : j46;
        long m134getOnTertiaryFixed0d7_KjU = (i2 & 16384) != 0 ? ColorLightTokens.INSTANCE.m134getOnTertiaryFixed0d7_KjU() : j47;
        if ((i2 & 32768) != 0) {
            j48 = ColorLightTokens.INSTANCE.m135getOnTertiaryFixedVariant0d7_KjU();
        }
        return m18lightColorScheme_VG5OTI(j49, m122getOnPrimary0d7_KjU, m139getPrimaryContainer0d7_KjU, m123getOnPrimaryContainer0d7_KjU, m117getInversePrimary0d7_KjU, m143getSecondary0d7_KjU, m126getOnSecondary0d7_KjU, m144getSecondaryContainer0d7_KjU, m127getOnSecondaryContainer0d7_KjU, m156getTertiary0d7_KjU, m132getOnTertiary0d7_KjU, m157getTertiaryContainer0d7_KjU, m133getOnTertiaryContainer0d7_KjU, m113getBackground0d7_KjU, m119getOnBackground0d7_KjU, m147getSurface0d7_KjU, m130getOnSurface0d7_KjU, m155getSurfaceVariant0d7_KjU, m131getOnSurfaceVariant0d7_KjU, j50, m118getInverseSurface0d7_KjU, m116getInverseOnSurface0d7_KjU, m114getError0d7_KjU, m120getOnError0d7_KjU, m115getErrorContainer0d7_KjU, m121getOnErrorContainer0d7_KjU, m136getOutline0d7_KjU, m137getOutlineVariant0d7_KjU, m142getScrim0d7_KjU, m148getSurfaceBright0d7_KjU, m149getSurfaceContainer0d7_KjU, m150getSurfaceContainerHigh0d7_KjU, m151getSurfaceContainerHighest0d7_KjU, m152getSurfaceContainerLow0d7_KjU, m153getSurfaceContainerLowest0d7_KjU, m154getSurfaceDim0d7_KjU, m140getPrimaryFixed0d7_KjU, m141getPrimaryFixedDim0d7_KjU, m124getOnPrimaryFixed0d7_KjU, m125getOnPrimaryFixedVariant0d7_KjU, m145getSecondaryFixed0d7_KjU, m146getSecondaryFixedDim0d7_KjU, m128getOnSecondaryFixed0d7_KjU, m129getOnSecondaryFixedVariant0d7_KjU, m158getTertiaryFixed0d7_KjU, m159getTertiaryFixedDim0d7_KjU, m134getOnTertiaryFixed0d7_KjU, j48);
    }

    /* renamed from: lightColorScheme-_VG5OTI, reason: not valid java name */
    public static final ColorScheme m18lightColorScheme_VG5OTI(long j, long j2, long j3, long j4, long j5, long j6, long j7, long j8, long j9, long j10, long j11, long j12, long j13, long j14, long j15, long j16, long j17, long j18, long j19, long j20, long j21, long j22, long j23, long j24, long j25, long j26, long j27, long j28, long j29, long j30, long j31, long j32, long j33, long j34, long j35, long j36, long j37, long j38, long j39, long j40, long j41, long j42, long j43, long j44, long j45, long j46, long j47, long j48) {
        return new ColorScheme(j, j2, j3, j4, j5, j6, j7, j8, j9, j10, j11, j12, j13, j14, j15, j16, j17, j18, j19, j20, j21, j22, j23, j24, j25, j26, j27, j28, j29, j30, j36, j31, j32, j33, j34, j35, j37, j38, j39, j40, j41, j42, j43, j44, j45, j46, j47, j48, null);
    }

    /* renamed from: darkColorScheme-_VG5OTI$default, reason: not valid java name */
    public static /* synthetic */ ColorScheme m17darkColorScheme_VG5OTI$default(long j, long j2, long j3, long j4, long j5, long j6, long j7, long j8, long j9, long j10, long j11, long j12, long j13, long j14, long j15, long j16, long j17, long j18, long j19, long j20, long j21, long j22, long j23, long j24, long j25, long j26, long j27, long j28, long j29, long j30, long j31, long j32, long j33, long j34, long j35, long j36, long j37, long j38, long j39, long j40, long j41, long j42, long j43, long j44, long j45, long j46, long j47, long j48, int i, int i2, Object obj) {
        long m91getPrimary0d7_KjU = (i & 1) != 0 ? ColorDarkTokens.INSTANCE.m91getPrimary0d7_KjU() : j;
        long m75getOnPrimary0d7_KjU = (i & 2) != 0 ? ColorDarkTokens.INSTANCE.m75getOnPrimary0d7_KjU() : j2;
        long m92getPrimaryContainer0d7_KjU = (i & 4) != 0 ? ColorDarkTokens.INSTANCE.m92getPrimaryContainer0d7_KjU() : j3;
        long m76getOnPrimaryContainer0d7_KjU = (i & 8) != 0 ? ColorDarkTokens.INSTANCE.m76getOnPrimaryContainer0d7_KjU() : j4;
        long m70getInversePrimary0d7_KjU = (i & 16) != 0 ? ColorDarkTokens.INSTANCE.m70getInversePrimary0d7_KjU() : j5;
        long m96getSecondary0d7_KjU = (i & 32) != 0 ? ColorDarkTokens.INSTANCE.m96getSecondary0d7_KjU() : j6;
        long m79getOnSecondary0d7_KjU = (i & 64) != 0 ? ColorDarkTokens.INSTANCE.m79getOnSecondary0d7_KjU() : j7;
        long j49 = m91getPrimary0d7_KjU;
        long m97getSecondaryContainer0d7_KjU = (i & 128) != 0 ? ColorDarkTokens.INSTANCE.m97getSecondaryContainer0d7_KjU() : j8;
        long m80getOnSecondaryContainer0d7_KjU = (i & 256) != 0 ? ColorDarkTokens.INSTANCE.m80getOnSecondaryContainer0d7_KjU() : j9;
        long m109getTertiary0d7_KjU = (i & 512) != 0 ? ColorDarkTokens.INSTANCE.m109getTertiary0d7_KjU() : j10;
        long m85getOnTertiary0d7_KjU = (i & 1024) != 0 ? ColorDarkTokens.INSTANCE.m85getOnTertiary0d7_KjU() : j11;
        long m110getTertiaryContainer0d7_KjU = (i & 2048) != 0 ? ColorDarkTokens.INSTANCE.m110getTertiaryContainer0d7_KjU() : j12;
        long m86getOnTertiaryContainer0d7_KjU = (i & 4096) != 0 ? ColorDarkTokens.INSTANCE.m86getOnTertiaryContainer0d7_KjU() : j13;
        long m66getBackground0d7_KjU = (i & 8192) != 0 ? ColorDarkTokens.INSTANCE.m66getBackground0d7_KjU() : j14;
        long m72getOnBackground0d7_KjU = (i & 16384) != 0 ? ColorDarkTokens.INSTANCE.m72getOnBackground0d7_KjU() : j15;
        long m100getSurface0d7_KjU = (i & 32768) != 0 ? ColorDarkTokens.INSTANCE.m100getSurface0d7_KjU() : j16;
        long m83getOnSurface0d7_KjU = (i & 65536) != 0 ? ColorDarkTokens.INSTANCE.m83getOnSurface0d7_KjU() : j17;
        long m108getSurfaceVariant0d7_KjU = (i & 131072) != 0 ? ColorDarkTokens.INSTANCE.m108getSurfaceVariant0d7_KjU() : j18;
        long m84getOnSurfaceVariant0d7_KjU = (i & 262144) != 0 ? ColorDarkTokens.INSTANCE.m84getOnSurfaceVariant0d7_KjU() : j19;
        long j50 = (i & 524288) != 0 ? j49 : j20;
        long m71getInverseSurface0d7_KjU = (i & 1048576) != 0 ? ColorDarkTokens.INSTANCE.m71getInverseSurface0d7_KjU() : j21;
        long m69getInverseOnSurface0d7_KjU = (i & 2097152) != 0 ? ColorDarkTokens.INSTANCE.m69getInverseOnSurface0d7_KjU() : j22;
        long m67getError0d7_KjU = (i & 4194304) != 0 ? ColorDarkTokens.INSTANCE.m67getError0d7_KjU() : j23;
        long m73getOnError0d7_KjU = (i & 8388608) != 0 ? ColorDarkTokens.INSTANCE.m73getOnError0d7_KjU() : j24;
        long m68getErrorContainer0d7_KjU = (i & 16777216) != 0 ? ColorDarkTokens.INSTANCE.m68getErrorContainer0d7_KjU() : j25;
        long m74getOnErrorContainer0d7_KjU = (i & 33554432) != 0 ? ColorDarkTokens.INSTANCE.m74getOnErrorContainer0d7_KjU() : j26;
        long m89getOutline0d7_KjU = (i & 67108864) != 0 ? ColorDarkTokens.INSTANCE.m89getOutline0d7_KjU() : j27;
        long m90getOutlineVariant0d7_KjU = (i & 134217728) != 0 ? ColorDarkTokens.INSTANCE.m90getOutlineVariant0d7_KjU() : j28;
        long m95getScrim0d7_KjU = (i & 268435456) != 0 ? ColorDarkTokens.INSTANCE.m95getScrim0d7_KjU() : j29;
        long m101getSurfaceBright0d7_KjU = (i & 536870912) != 0 ? ColorDarkTokens.INSTANCE.m101getSurfaceBright0d7_KjU() : j30;
        long m102getSurfaceContainer0d7_KjU = (i & 1073741824) != 0 ? ColorDarkTokens.INSTANCE.m102getSurfaceContainer0d7_KjU() : j31;
        long m103getSurfaceContainerHigh0d7_KjU = (i & Integer.MIN_VALUE) != 0 ? ColorDarkTokens.INSTANCE.m103getSurfaceContainerHigh0d7_KjU() : j32;
        long m104getSurfaceContainerHighest0d7_KjU = (i2 & 1) != 0 ? ColorDarkTokens.INSTANCE.m104getSurfaceContainerHighest0d7_KjU() : j33;
        long m105getSurfaceContainerLow0d7_KjU = (i2 & 2) != 0 ? ColorDarkTokens.INSTANCE.m105getSurfaceContainerLow0d7_KjU() : j34;
        long m106getSurfaceContainerLowest0d7_KjU = (i2 & 4) != 0 ? ColorDarkTokens.INSTANCE.m106getSurfaceContainerLowest0d7_KjU() : j35;
        long m107getSurfaceDim0d7_KjU = (i2 & 8) != 0 ? ColorDarkTokens.INSTANCE.m107getSurfaceDim0d7_KjU() : j36;
        long m93getPrimaryFixed0d7_KjU = (i2 & 16) != 0 ? ColorDarkTokens.INSTANCE.m93getPrimaryFixed0d7_KjU() : j37;
        long m94getPrimaryFixedDim0d7_KjU = (i2 & 32) != 0 ? ColorDarkTokens.INSTANCE.m94getPrimaryFixedDim0d7_KjU() : j38;
        long m77getOnPrimaryFixed0d7_KjU = (i2 & 64) != 0 ? ColorDarkTokens.INSTANCE.m77getOnPrimaryFixed0d7_KjU() : j39;
        long m78getOnPrimaryFixedVariant0d7_KjU = (i2 & 128) != 0 ? ColorDarkTokens.INSTANCE.m78getOnPrimaryFixedVariant0d7_KjU() : j40;
        long m98getSecondaryFixed0d7_KjU = (i2 & 256) != 0 ? ColorDarkTokens.INSTANCE.m98getSecondaryFixed0d7_KjU() : j41;
        long m99getSecondaryFixedDim0d7_KjU = (i2 & 512) != 0 ? ColorDarkTokens.INSTANCE.m99getSecondaryFixedDim0d7_KjU() : j42;
        long m81getOnSecondaryFixed0d7_KjU = (i2 & 1024) != 0 ? ColorDarkTokens.INSTANCE.m81getOnSecondaryFixed0d7_KjU() : j43;
        long m82getOnSecondaryFixedVariant0d7_KjU = (i2 & 2048) != 0 ? ColorDarkTokens.INSTANCE.m82getOnSecondaryFixedVariant0d7_KjU() : j44;
        long m111getTertiaryFixed0d7_KjU = (i2 & 4096) != 0 ? ColorDarkTokens.INSTANCE.m111getTertiaryFixed0d7_KjU() : j45;
        long m112getTertiaryFixedDim0d7_KjU = (i2 & 8192) != 0 ? ColorDarkTokens.INSTANCE.m112getTertiaryFixedDim0d7_KjU() : j46;
        long m87getOnTertiaryFixed0d7_KjU = (i2 & 16384) != 0 ? ColorDarkTokens.INSTANCE.m87getOnTertiaryFixed0d7_KjU() : j47;
        if ((i2 & 32768) != 0) {
            j48 = ColorDarkTokens.INSTANCE.m88getOnTertiaryFixedVariant0d7_KjU();
        }
        return m16darkColorScheme_VG5OTI(j49, m75getOnPrimary0d7_KjU, m92getPrimaryContainer0d7_KjU, m76getOnPrimaryContainer0d7_KjU, m70getInversePrimary0d7_KjU, m96getSecondary0d7_KjU, m79getOnSecondary0d7_KjU, m97getSecondaryContainer0d7_KjU, m80getOnSecondaryContainer0d7_KjU, m109getTertiary0d7_KjU, m85getOnTertiary0d7_KjU, m110getTertiaryContainer0d7_KjU, m86getOnTertiaryContainer0d7_KjU, m66getBackground0d7_KjU, m72getOnBackground0d7_KjU, m100getSurface0d7_KjU, m83getOnSurface0d7_KjU, m108getSurfaceVariant0d7_KjU, m84getOnSurfaceVariant0d7_KjU, j50, m71getInverseSurface0d7_KjU, m69getInverseOnSurface0d7_KjU, m67getError0d7_KjU, m73getOnError0d7_KjU, m68getErrorContainer0d7_KjU, m74getOnErrorContainer0d7_KjU, m89getOutline0d7_KjU, m90getOutlineVariant0d7_KjU, m95getScrim0d7_KjU, m101getSurfaceBright0d7_KjU, m102getSurfaceContainer0d7_KjU, m103getSurfaceContainerHigh0d7_KjU, m104getSurfaceContainerHighest0d7_KjU, m105getSurfaceContainerLow0d7_KjU, m106getSurfaceContainerLowest0d7_KjU, m107getSurfaceDim0d7_KjU, m93getPrimaryFixed0d7_KjU, m94getPrimaryFixedDim0d7_KjU, m77getOnPrimaryFixed0d7_KjU, m78getOnPrimaryFixedVariant0d7_KjU, m98getSecondaryFixed0d7_KjU, m99getSecondaryFixedDim0d7_KjU, m81getOnSecondaryFixed0d7_KjU, m82getOnSecondaryFixedVariant0d7_KjU, m111getTertiaryFixed0d7_KjU, m112getTertiaryFixedDim0d7_KjU, m87getOnTertiaryFixed0d7_KjU, j48);
    }

    /* renamed from: darkColorScheme-_VG5OTI, reason: not valid java name */
    public static final ColorScheme m16darkColorScheme_VG5OTI(long j, long j2, long j3, long j4, long j5, long j6, long j7, long j8, long j9, long j10, long j11, long j12, long j13, long j14, long j15, long j16, long j17, long j18, long j19, long j20, long j21, long j22, long j23, long j24, long j25, long j26, long j27, long j28, long j29, long j30, long j31, long j32, long j33, long j34, long j35, long j36, long j37, long j38, long j39, long j40, long j41, long j42, long j43, long j44, long j45, long j46, long j47, long j48) {
        return new ColorScheme(j, j2, j3, j4, j5, j6, j7, j8, j9, j10, j11, j12, j13, j14, j15, j16, j17, j18, j19, j20, j21, j22, j23, j24, j25, j26, j27, j28, j29, j30, j36, j31, j32, j33, j34, j35, j37, j38, j39, j40, j41, j42, j43, j44, j45, j46, j47, j48, null);
    }

    public static final ProvidableCompositionLocal getLocalColorScheme() {
        return LocalColorScheme;
    }

    /* renamed from: $r8$lambda$WTrqd-W8n7n4AOvyq0V0sKKUblo, reason: not valid java name */
    public static boolean m14$r8$lambda$WTrqdW8n7n4AOvyq0V0sKKUblo() {
        return true;
    }
}
