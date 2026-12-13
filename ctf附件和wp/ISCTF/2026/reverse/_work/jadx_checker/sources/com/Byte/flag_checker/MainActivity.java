package com.Byte.flag_checker;

import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.TextView;
import androidx.activity.ComponentActivity;
import com.Byte.flag_checker.check.DebugChecker;

/* loaded from: classes.dex */
public class MainActivity extends ComponentActivity {
    private EditText flagInput;
    private View resultContainer;
    private ImageView resultImage;
    private TextView resultText;

    private static native int nativeCheck(String str);

    static {
        System.loadLibrary("flagChecker");
    }

    @Override // androidx.activity.ComponentActivity, androidx.core.app.ComponentActivity, android.app.Activity
    public void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        SignatureVerifier.verifyOrExit(this);
        if (DebugChecker.check_debuggable(this) == 1) {
            System.exit(-1);
        }
        setContentView(R.layout.activity_main);
        this.flagInput = (EditText) findViewById(R.id.flag_input);
        Button button = (Button) findViewById(R.id.submit_button);
        this.resultContainer = findViewById(R.id.result_container);
        this.resultImage = (ImageView) findViewById(R.id.result_image);
        this.resultText = (TextView) findViewById(R.id.result_text);
        button.setOnClickListener(new View.OnClickListener() { // from class: com.Byte.flag_checker.MainActivity.1
            @Override // android.view.View.OnClickListener
            public void onClick(View view) {
                MainActivity.this.handleSubmit();
            }
        });
        this.flagInput.setOnEditorActionListener(new TextView.OnEditorActionListener() { // from class: com.Byte.flag_checker.MainActivity$$ExternalSyntheticLambda0
            @Override // android.widget.TextView.OnEditorActionListener
            public final boolean onEditorAction(TextView textView, int i, KeyEvent keyEvent) {
                return MainActivity.$r8$lambda$Vo61iG0RMacv0oNl4CMkayT1gxY(MainActivity.this, textView, i, keyEvent);
            }
        });
    }

    public static /* synthetic */ boolean $r8$lambda$Vo61iG0RMacv0oNl4CMkayT1gxY(MainActivity mainActivity, TextView textView, int i, KeyEvent keyEvent) {
        if (i == 6) {
            mainActivity.handleSubmit();
            return true;
        }
        mainActivity.getClass();
        return false;
    }

    public void handleSubmit() {
        String trim = this.flagInput.getText().toString().trim();
        if (trim.isEmpty()) {
            this.resultContainer.setVisibility(8);
            this.flagInput.setError(getString(R.string.flag_required));
            this.flagInput.requestFocus();
            return;
        }
        this.flagInput.setError(null);
        boolean handleFlag = handleFlag(trim);
        ImageView imageView = this.resultImage;
        if (handleFlag) {
            imageView.setImageResource(R.drawable.result_correct);
            this.resultImage.setContentDescription(getString(R.string.correct_image_description));
            this.resultText.setText(R.string.flag_correct);
            this.resultText.setTextColor(getColor(R.color.result_correct));
        } else {
            imageView.setImageResource(R.drawable.result_wrong);
            this.resultImage.setContentDescription(getString(R.string.wrong_image_description));
            this.resultText.setText(R.string.flag_wrong);
            this.resultText.setTextColor(getColor(R.color.result_wrong));
        }
        this.resultContainer.setVisibility(0);
        hideKeyboard();
    }

    private void hideKeyboard() {
        ((InputMethodManager) getSystemService("input_method")).hideSoftInputFromWindow(this.flagInput.getWindowToken(), 0);
        this.flagInput.clearFocus();
    }

    private boolean handleFlag(String str) {
        char c = 0;
        boolean z = false;
        while (true) {
            switch (c ^ 48879) {
                case -559038743:
                    return z;
                case -559038742:
                    z = false;
                    c = 6;
                case -559038741:
                    Math.random();
                    if (nativeCheck(str) == 1) {
                        z = true;
                        c = 6;
                    }
                    z = false;
                    c = 6;
                case -559038740:
                    c = str.endsWith("}") ? (char) 4 : (char) 5;
                case -559038739:
                    if (str.length() == 54) {
                        c = 3;
                    }
                case -559038738:
                    if (str.startsWith("ISCTF{")) {
                        c = 2;
                    }
                case -559038737:
                    if (System.currentTimeMillis() < 0) {
                        z = true;
                    }
                    if (str != null) {
                        c = 1;
                    }
                default:
                    return false;
            }
        }
    }
}
