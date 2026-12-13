package androidx.compose.material3;

import android.R;
import android.content.Context;
import android.os.Build;
import androidx.compose.material3.internal.colorUtil.Cam;
import androidx.compose.material3.internal.colorUtil.CamUtils;
import androidx.compose.ui.graphics.ColorKt;

/* loaded from: classes.dex */
public abstract class DynamicTonalPaletteKt {
    public static final TonalPalette dynamicTonalPalette(Context context) {
        ColorResourceHelper colorResourceHelper = ColorResourceHelper.INSTANCE;
        return new TonalPalette(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_0), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_10), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 98.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 96.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_50), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 94.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 92.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_100), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 87.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_200), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_300), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_400), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_500), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_700), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 24.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 22.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_800), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 17.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 12.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_900), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 6.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_600), 4.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral1_1000), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_0), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_10), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 98.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 96.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_50), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 94.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 92.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_100), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 87.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_200), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_300), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_400), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_500), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_700), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 24.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 22.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_800), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 17.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 12.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_900), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 6.0f), m20setLuminanceDxMtmZc(colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_600), 4.0f), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_neutral2_1000), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_0), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_10), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_50), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_100), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_200), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_300), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_400), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_500), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_600), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_700), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_800), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_900), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent1_1000), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_0), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_10), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_50), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_100), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_200), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_300), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_400), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_500), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_600), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_700), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_800), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_900), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent2_1000), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_0), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_10), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_50), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_100), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_200), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_300), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_400), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_500), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_600), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_700), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_800), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_900), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_accent3_1000), null);
    }

    public static final ColorScheme dynamicLightColorScheme(Context context) {
        if (Build.VERSION.SDK_INT >= 34) {
            return dynamicLightColorScheme34(context);
        }
        return dynamicLightColorScheme31(dynamicTonalPalette(context));
    }

    public static final ColorScheme dynamicDarkColorScheme(Context context) {
        if (Build.VERSION.SDK_INT >= 34) {
            return dynamicDarkColorScheme34(context);
        }
        return dynamicDarkColorScheme31(dynamicTonalPalette(context));
    }

    /* renamed from: setLuminance-DxMtmZc, reason: not valid java name */
    public static final long m20setLuminanceDxMtmZc(long j, float f) {
        double d = f;
        if ((d < 1.0E-4d) | (d > 99.9999d)) {
            return ColorKt.Color(CamUtils.INSTANCE.argbFromLstar(d));
        }
        Cam.Companion companion = Cam.Companion;
        Cam fromInt = companion.fromInt(ColorKt.m318toArgb8_81llA(j));
        return ColorKt.Color(companion.getInt(fromInt.getHue(), fromInt.getChroma(), f));
    }

    public static final ColorScheme dynamicLightColorScheme31(TonalPalette tonalPalette) {
        long m49getPrimary400d7_KjU = tonalPalette.m49getPrimary400d7_KjU();
        long m46getPrimary1000d7_KjU = tonalPalette.m46getPrimary1000d7_KjU();
        long m51getPrimary900d7_KjU = tonalPalette.m51getPrimary900d7_KjU();
        long m45getPrimary100d7_KjU = tonalPalette.m45getPrimary100d7_KjU();
        long m50getPrimary800d7_KjU = tonalPalette.m50getPrimary800d7_KjU();
        long m56getSecondary400d7_KjU = tonalPalette.m56getSecondary400d7_KjU();
        long m53getSecondary1000d7_KjU = tonalPalette.m53getSecondary1000d7_KjU();
        long m58getSecondary900d7_KjU = tonalPalette.m58getSecondary900d7_KjU();
        long m52getSecondary100d7_KjU = tonalPalette.m52getSecondary100d7_KjU();
        long m63getTertiary400d7_KjU = tonalPalette.m63getTertiary400d7_KjU();
        long m60getTertiary1000d7_KjU = tonalPalette.m60getTertiary1000d7_KjU();
        long m65getTertiary900d7_KjU = tonalPalette.m65getTertiary900d7_KjU();
        long m59getTertiary100d7_KjU = tonalPalette.m59getTertiary100d7_KjU();
        long m44getNeutralVariant980d7_KjU = tonalPalette.m44getNeutralVariant980d7_KjU();
        long m25getNeutralVariant100d7_KjU = tonalPalette.m25getNeutralVariant100d7_KjU();
        long m44getNeutralVariant980d7_KjU2 = tonalPalette.m44getNeutralVariant980d7_KjU();
        long m25getNeutralVariant100d7_KjU2 = tonalPalette.m25getNeutralVariant100d7_KjU();
        long m39getNeutralVariant900d7_KjU = tonalPalette.m39getNeutralVariant900d7_KjU();
        long m32getNeutralVariant300d7_KjU = tonalPalette.m32getNeutralVariant300d7_KjU();
        long m29getNeutralVariant200d7_KjU = tonalPalette.m29getNeutralVariant200d7_KjU();
        long m42getNeutralVariant950d7_KjU = tonalPalette.m42getNeutralVariant950d7_KjU();
        long m34getNeutralVariant500d7_KjU = tonalPalette.m34getNeutralVariant500d7_KjU();
        long m37getNeutralVariant800d7_KjU = tonalPalette.m37getNeutralVariant800d7_KjU();
        long m24getNeutralVariant00d7_KjU = tonalPalette.m24getNeutralVariant00d7_KjU();
        long m44getNeutralVariant980d7_KjU3 = tonalPalette.m44getNeutralVariant980d7_KjU();
        long m38getNeutralVariant870d7_KjU = tonalPalette.m38getNeutralVariant870d7_KjU();
        return ColorSchemeKt.m19lightColorScheme_VG5OTI$default(m49getPrimary400d7_KjU, m46getPrimary1000d7_KjU, m51getPrimary900d7_KjU, m45getPrimary100d7_KjU, m50getPrimary800d7_KjU, m56getSecondary400d7_KjU, m53getSecondary1000d7_KjU, m58getSecondary900d7_KjU, m52getSecondary100d7_KjU, m63getTertiary400d7_KjU, m60getTertiary1000d7_KjU, m65getTertiary900d7_KjU, m59getTertiary100d7_KjU, m44getNeutralVariant980d7_KjU, m25getNeutralVariant100d7_KjU, m44getNeutralVariant980d7_KjU2, m25getNeutralVariant100d7_KjU2, m39getNeutralVariant900d7_KjU, m32getNeutralVariant300d7_KjU, tonalPalette.m49getPrimary400d7_KjU(), m29getNeutralVariant200d7_KjU, m42getNeutralVariant950d7_KjU, 0L, 0L, 0L, 0L, m34getNeutralVariant500d7_KjU, m37getNeutralVariant800d7_KjU, m24getNeutralVariant00d7_KjU, m44getNeutralVariant980d7_KjU3, tonalPalette.m41getNeutralVariant940d7_KjU(), tonalPalette.m40getNeutralVariant920d7_KjU(), tonalPalette.m39getNeutralVariant900d7_KjU(), tonalPalette.m43getNeutralVariant960d7_KjU(), tonalPalette.m26getNeutralVariant1000d7_KjU(), m38getNeutralVariant870d7_KjU, tonalPalette.m51getPrimary900d7_KjU(), tonalPalette.m50getPrimary800d7_KjU(), tonalPalette.m45getPrimary100d7_KjU(), tonalPalette.m48getPrimary300d7_KjU(), tonalPalette.m58getSecondary900d7_KjU(), tonalPalette.m57getSecondary800d7_KjU(), tonalPalette.m52getSecondary100d7_KjU(), tonalPalette.m55getSecondary300d7_KjU(), tonalPalette.m65getTertiary900d7_KjU(), tonalPalette.m64getTertiary800d7_KjU(), tonalPalette.m59getTertiary100d7_KjU(), tonalPalette.m62getTertiary300d7_KjU(), 62914560, 0, null);
    }

    public static final ColorScheme dynamicLightColorScheme34(Context context) {
        ColorResourceHelper colorResourceHelper = ColorResourceHelper.INSTANCE;
        long m12getColorWaAFU9c = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_light);
        long m12getColorWaAFU9c2 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_light);
        long m12getColorWaAFU9c3 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_container_light);
        long m12getColorWaAFU9c4 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_container_light);
        long m12getColorWaAFU9c5 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_dark);
        long m12getColorWaAFU9c6 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_light);
        long m12getColorWaAFU9c7 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_light);
        long m12getColorWaAFU9c8 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_container_light);
        long m12getColorWaAFU9c9 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_container_light);
        long m12getColorWaAFU9c10 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_light);
        long m12getColorWaAFU9c11 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_light);
        long m12getColorWaAFU9c12 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_container_light);
        long m12getColorWaAFU9c13 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_container_light);
        long m12getColorWaAFU9c14 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_background_light);
        long m12getColorWaAFU9c15 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_background_light);
        long m12getColorWaAFU9c16 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_light);
        long m12getColorWaAFU9c17 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_surface_light);
        long m12getColorWaAFU9c18 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_variant_light);
        long m12getColorWaAFU9c19 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_surface_variant_light);
        long m12getColorWaAFU9c20 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_dark);
        long m12getColorWaAFU9c21 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_surface_dark);
        long m12getColorWaAFU9c22 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_outline_light);
        long m12getColorWaAFU9c23 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_outline_variant_light);
        long m12getColorWaAFU9c24 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_bright_light);
        long m12getColorWaAFU9c25 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_dim_light);
        return ColorSchemeKt.m19lightColorScheme_VG5OTI$default(m12getColorWaAFU9c, m12getColorWaAFU9c2, m12getColorWaAFU9c3, m12getColorWaAFU9c4, m12getColorWaAFU9c5, m12getColorWaAFU9c6, m12getColorWaAFU9c7, m12getColorWaAFU9c8, m12getColorWaAFU9c9, m12getColorWaAFU9c10, m12getColorWaAFU9c11, m12getColorWaAFU9c12, m12getColorWaAFU9c13, m12getColorWaAFU9c14, m12getColorWaAFU9c15, m12getColorWaAFU9c16, m12getColorWaAFU9c17, m12getColorWaAFU9c18, m12getColorWaAFU9c19, colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_light), m12getColorWaAFU9c20, m12getColorWaAFU9c21, 0L, 0L, 0L, 0L, m12getColorWaAFU9c22, m12getColorWaAFU9c23, 0L, m12getColorWaAFU9c24, colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_light), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_high_light), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_highest_light), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_low_light), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_lowest_light), m12getColorWaAFU9c25, colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_fixed_dim), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_fixed_variant), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_fixed_dim), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_fixed_variant), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_fixed_dim), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_fixed_variant), 331350016, 0, null);
    }

    public static final ColorScheme dynamicDarkColorScheme31(TonalPalette tonalPalette) {
        long m50getPrimary800d7_KjU = tonalPalette.m50getPrimary800d7_KjU();
        long m47getPrimary200d7_KjU = tonalPalette.m47getPrimary200d7_KjU();
        long m48getPrimary300d7_KjU = tonalPalette.m48getPrimary300d7_KjU();
        long m51getPrimary900d7_KjU = tonalPalette.m51getPrimary900d7_KjU();
        long m49getPrimary400d7_KjU = tonalPalette.m49getPrimary400d7_KjU();
        long m57getSecondary800d7_KjU = tonalPalette.m57getSecondary800d7_KjU();
        long m54getSecondary200d7_KjU = tonalPalette.m54getSecondary200d7_KjU();
        long m55getSecondary300d7_KjU = tonalPalette.m55getSecondary300d7_KjU();
        long m58getSecondary900d7_KjU = tonalPalette.m58getSecondary900d7_KjU();
        long m64getTertiary800d7_KjU = tonalPalette.m64getTertiary800d7_KjU();
        long m61getTertiary200d7_KjU = tonalPalette.m61getTertiary200d7_KjU();
        long m62getTertiary300d7_KjU = tonalPalette.m62getTertiary300d7_KjU();
        long m65getTertiary900d7_KjU = tonalPalette.m65getTertiary900d7_KjU();
        long m35getNeutralVariant60d7_KjU = tonalPalette.m35getNeutralVariant60d7_KjU();
        long m39getNeutralVariant900d7_KjU = tonalPalette.m39getNeutralVariant900d7_KjU();
        long m35getNeutralVariant60d7_KjU2 = tonalPalette.m35getNeutralVariant60d7_KjU();
        long m39getNeutralVariant900d7_KjU2 = tonalPalette.m39getNeutralVariant900d7_KjU();
        long m32getNeutralVariant300d7_KjU = tonalPalette.m32getNeutralVariant300d7_KjU();
        long m37getNeutralVariant800d7_KjU = tonalPalette.m37getNeutralVariant800d7_KjU();
        long m39getNeutralVariant900d7_KjU3 = tonalPalette.m39getNeutralVariant900d7_KjU();
        long m29getNeutralVariant200d7_KjU = tonalPalette.m29getNeutralVariant200d7_KjU();
        long m36getNeutralVariant600d7_KjU = tonalPalette.m36getNeutralVariant600d7_KjU();
        long m32getNeutralVariant300d7_KjU2 = tonalPalette.m32getNeutralVariant300d7_KjU();
        long m24getNeutralVariant00d7_KjU = tonalPalette.m24getNeutralVariant00d7_KjU();
        long m31getNeutralVariant240d7_KjU = tonalPalette.m31getNeutralVariant240d7_KjU();
        long m35getNeutralVariant60d7_KjU3 = tonalPalette.m35getNeutralVariant60d7_KjU();
        return ColorSchemeKt.m17darkColorScheme_VG5OTI$default(m50getPrimary800d7_KjU, m47getPrimary200d7_KjU, m48getPrimary300d7_KjU, m51getPrimary900d7_KjU, m49getPrimary400d7_KjU, m57getSecondary800d7_KjU, m54getSecondary200d7_KjU, m55getSecondary300d7_KjU, m58getSecondary900d7_KjU, m64getTertiary800d7_KjU, m61getTertiary200d7_KjU, m62getTertiary300d7_KjU, m65getTertiary900d7_KjU, m35getNeutralVariant60d7_KjU, m39getNeutralVariant900d7_KjU, m35getNeutralVariant60d7_KjU2, m39getNeutralVariant900d7_KjU2, m32getNeutralVariant300d7_KjU, m37getNeutralVariant800d7_KjU, tonalPalette.m50getPrimary800d7_KjU(), m39getNeutralVariant900d7_KjU3, m29getNeutralVariant200d7_KjU, 0L, 0L, 0L, 0L, m36getNeutralVariant600d7_KjU, m32getNeutralVariant300d7_KjU2, m24getNeutralVariant00d7_KjU, m31getNeutralVariant240d7_KjU, tonalPalette.m27getNeutralVariant120d7_KjU(), tonalPalette.m28getNeutralVariant170d7_KjU(), tonalPalette.m30getNeutralVariant220d7_KjU(), tonalPalette.m25getNeutralVariant100d7_KjU(), tonalPalette.m33getNeutralVariant40d7_KjU(), m35getNeutralVariant60d7_KjU3, tonalPalette.m51getPrimary900d7_KjU(), tonalPalette.m50getPrimary800d7_KjU(), tonalPalette.m45getPrimary100d7_KjU(), tonalPalette.m48getPrimary300d7_KjU(), tonalPalette.m58getSecondary900d7_KjU(), tonalPalette.m57getSecondary800d7_KjU(), tonalPalette.m52getSecondary100d7_KjU(), tonalPalette.m55getSecondary300d7_KjU(), tonalPalette.m65getTertiary900d7_KjU(), tonalPalette.m64getTertiary800d7_KjU(), tonalPalette.m59getTertiary100d7_KjU(), tonalPalette.m62getTertiary300d7_KjU(), 62914560, 0, null);
    }

    public static final ColorScheme dynamicDarkColorScheme34(Context context) {
        ColorResourceHelper colorResourceHelper = ColorResourceHelper.INSTANCE;
        long m12getColorWaAFU9c = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_dark);
        long m12getColorWaAFU9c2 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_dark);
        long m12getColorWaAFU9c3 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_container_dark);
        long m12getColorWaAFU9c4 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_container_dark);
        long m12getColorWaAFU9c5 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_light);
        long m12getColorWaAFU9c6 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_dark);
        long m12getColorWaAFU9c7 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_dark);
        long m12getColorWaAFU9c8 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_container_dark);
        long m12getColorWaAFU9c9 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_container_dark);
        long m12getColorWaAFU9c10 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_dark);
        long m12getColorWaAFU9c11 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_dark);
        long m12getColorWaAFU9c12 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_container_dark);
        long m12getColorWaAFU9c13 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_container_dark);
        long m12getColorWaAFU9c14 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_background_dark);
        long m12getColorWaAFU9c15 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_background_dark);
        long m12getColorWaAFU9c16 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_dark);
        long m12getColorWaAFU9c17 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_surface_dark);
        long m12getColorWaAFU9c18 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_variant_dark);
        long m12getColorWaAFU9c19 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_surface_variant_dark);
        long m12getColorWaAFU9c20 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_light);
        long m12getColorWaAFU9c21 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_surface_light);
        long m12getColorWaAFU9c22 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_outline_dark);
        long m12getColorWaAFU9c23 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_outline_variant_dark);
        long m12getColorWaAFU9c24 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_bright_dark);
        long m12getColorWaAFU9c25 = colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_dim_dark);
        return ColorSchemeKt.m17darkColorScheme_VG5OTI$default(m12getColorWaAFU9c, m12getColorWaAFU9c2, m12getColorWaAFU9c3, m12getColorWaAFU9c4, m12getColorWaAFU9c5, m12getColorWaAFU9c6, m12getColorWaAFU9c7, m12getColorWaAFU9c8, m12getColorWaAFU9c9, m12getColorWaAFU9c10, m12getColorWaAFU9c11, m12getColorWaAFU9c12, m12getColorWaAFU9c13, m12getColorWaAFU9c14, m12getColorWaAFU9c15, m12getColorWaAFU9c16, m12getColorWaAFU9c17, m12getColorWaAFU9c18, m12getColorWaAFU9c19, colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_dark), m12getColorWaAFU9c20, m12getColorWaAFU9c21, 0L, 0L, 0L, 0L, m12getColorWaAFU9c22, m12getColorWaAFU9c23, 0L, m12getColorWaAFU9c24, colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_dark), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_high_dark), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_highest_dark), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_low_dark), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_surface_container_lowest_dark), m12getColorWaAFU9c25, colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_primary_fixed_dim), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_primary_fixed_variant), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_secondary_fixed_dim), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_secondary_fixed_variant), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_tertiary_fixed_dim), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_fixed), colorResourceHelper.m12getColorWaAFU9c(context, R.color.system_on_tertiary_fixed_variant), 331350016, 0, null);
    }
}
