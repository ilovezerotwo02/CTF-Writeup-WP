package androidx.compose.ui.graphics.colorspace;

import androidx.collection.IntObjectMapKt;
import androidx.collection.MutableIntObjectMap;
import androidx.compose.ui.graphics.colorspace.RenderIntent;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class ConnectorKt {
    public static final MutableIntObjectMap Connectors;

    public static final MutableIntObjectMap getConnectors() {
        return Connectors;
    }

    static {
        ColorSpaces colorSpaces = ColorSpaces.INSTANCE;
        int id$ui_graphics = colorSpaces.getSrgb().getId$ui_graphics();
        int id$ui_graphics2 = colorSpaces.getSrgb().getId$ui_graphics();
        RenderIntent.Companion companion = RenderIntent.Companion;
        DefaultConstructorMarker defaultConstructorMarker = null;
        Connectors = IntObjectMapKt.mutableIntObjectMapOf(id$ui_graphics | (id$ui_graphics2 << 6) | (companion.m339getPerceptualuksYyKA() << 12), Connector.Companion.identity$ui_graphics(colorSpaces.getSrgb()), colorSpaces.getSrgb().getId$ui_graphics() | (colorSpaces.getOklab().getId$ui_graphics() << 6) | (companion.m339getPerceptualuksYyKA() << 12), new Connector(colorSpaces.getSrgb(), colorSpaces.getOklab(), companion.m339getPerceptualuksYyKA(), defaultConstructorMarker), colorSpaces.getOklab().getId$ui_graphics() | (colorSpaces.getSrgb().getId$ui_graphics() << 6) | (companion.m339getPerceptualuksYyKA() << 12), new Connector(colorSpaces.getOklab(), colorSpaces.getSrgb(), companion.m339getPerceptualuksYyKA(), defaultConstructorMarker));
    }
}
