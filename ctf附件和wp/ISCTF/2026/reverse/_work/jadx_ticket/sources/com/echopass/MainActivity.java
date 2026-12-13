package com.echopass;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.graphics.Typeface;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import com.echopass.core.LicenseGate;
import com.echopass.legacy.LegacyLicenseVerifier;

/* loaded from: classes.dex */
public class MainActivity extends Activity implements View.OnClickListener {
    private TextView footer;
    private EditText input;
    private TextView result;
    private Button verify;

    @Override // android.app.Activity
    protected void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        ScrollView scrollView = new ScrollView(this);
        LinearLayout linearLayout = new LinearLayout(this);
        linearLayout.setOrientation(1);
        linearLayout.setPadding(dp(24), dp(32), dp(24), dp(24));
        scrollView.addView(linearLayout);
        TextView textView = new TextView(this);
        textView.setText(Brand.TITLE);
        textView.setTextSize(26.0f);
        textView.setTypeface(Typeface.DEFAULT_BOLD);
        textView.setTextColor(-14996961);
        linearLayout.addView(textView);
        TextView textView2 = new TextView(this);
        textView2.setText(Brand.SUBTITLE);
        textView2.setTextSize(13.0f);
        textView2.setTextColor(-9734802);
        textView2.setPadding(0, dp(6), 0, dp(20));
        linearLayout.addView(textView2);
        TextView textView3 = new TextView(this);
        textView3.setText("输入通行证以校验设备授权。有效通行证格式为 ISCTF{...}，内部载荷 32 个字符。");
        textView3.setTextSize(14.0f);
        textView3.setTextColor(-12826048);
        textView3.setLineSpacing(dp(3), 1.0f);
        linearLayout.addView(textView3);
        EditText editText = new EditText(this);
        this.input = editText;
        editText.setHint("ISCTF{...}");
        this.input.setSingleLine(true);
        this.input.setTextSize(15.0f);
        this.input.setTypeface(Typeface.MONOSPACE);
        this.input.setInputType(145);
        LinearLayout.LayoutParams layoutParams = new LinearLayout.LayoutParams(-1, -2);
        layoutParams.topMargin = dp(20);
        linearLayout.addView(this.input, layoutParams);
        Button button = new Button(this);
        this.verify = button;
        button.setText("验证通行证");
        this.verify.setAllCaps(false);
        this.verify.setOnClickListener(this);
        LinearLayout.LayoutParams layoutParams2 = new LinearLayout.LayoutParams(-1, -2);
        layoutParams2.topMargin = dp(12);
        linearLayout.addView(this.verify, layoutParams2);
        TextView textView4 = new TextView(this);
        this.result = textView4;
        textView4.setTextSize(16.0f);
        this.result.setGravity(17);
        this.result.setPadding(0, dp(20), 0, dp(20));
        linearLayout.addView(this.result);
        linearLayout.addView(new View(this), new LinearLayout.LayoutParams(-1, dp(40)));
        TextView textView5 = new TextView(this);
        this.footer = textView5;
        textView5.setText(Brand.FOOTER);
        this.footer.setTextSize(12.0f);
        this.footer.setTextColor(-7695220);
        this.footer.setGravity(17);
        this.footer.setPadding(0, dp(8), 0, dp(8));
        this.footer.setOnClickListener(this);
        linearLayout.addView(this.footer);
        setContentView(scrollView);
    }

    @Override // android.view.View.OnClickListener
    public void onClick(View view) {
        if (view == this.verify) {
            checkPass();
        } else if (view == this.footer) {
            runCompatSelfTest();
        }
    }

    private void checkPass() {
        String trim = this.input.getText() == null ? "" : this.input.getText().toString().trim();
        if (trim.isEmpty()) {
            this.result.setTextColor(-7705285);
            this.result.setText("请输入通行证");
        } else if (LicenseGate.verify(trim)) {
            this.result.setTextColor(-14779596);
            this.result.setText("通行证有效");
        } else {
            this.result.setTextColor(-5232086);
            this.result.setText("通行证无效");
        }
    }

    private void runCompatSelfTest() {
        String trim = this.input.getText() == null ? "" : this.input.getText().toString().trim();
        if (trim.isEmpty()) {
            Toast.makeText(this, "请先填写待自检的内容", 0).show();
            return;
        }
        String str = LegacyLicenseVerifier.verify(trim) ? "自检通过：当前内容与 2.3.x 兼容校验链一致。\n\n注意：该结果不代表设备授权通过。" : "自检失败：当前内容与 2.3.x 兼容校验链不一致。\n\n提示：兼容性自检只覆盖旧版链路。";
        AlertDialog.Builder builder = new AlertDialog.Builder(this);
        builder.setTitle("旧版兼容性自检");
        builder.setMessage(str);
        builder.setPositiveButton("知道了", (DialogInterface.OnClickListener) null);
        builder.show();
    }

    private int dp(int i) {
        return (int) ((i * getResources().getDisplayMetrics().density) + 0.5f);
    }
}
