package ctf.fridagate;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

/* loaded from: classes2.dex */
public class MainActivity extends Activity {
    private EditText input;
    private TextView result;

    @Override // android.app.Activity
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(1);
        root.setPadding(32, 48, 32, 32);
        root.setGravity(1);
        TextView title = new TextView(this);
        title.setText("taffy欢迎你喵");
        title.setTextColor(-1);
        title.setTextSize(25.0f);
        title.setGravity(17);
        title.setPadding(0, 0, 0, 16);
        LinearLayout.LayoutParams titleParams = new LinearLayout.LayoutParams(-1, -2);
        root.addView(title, titleParams);
        TextView subtitle = new TextView(this);
        subtitle.setText("taffy的flag在哪呢，为什么找不到啊喵，taffy让你去试试用frida喵");
        subtitle.setTextColor(Color.rgb(180, 195, 220));
        subtitle.setTextSize(15.0f);
        subtitle.setGravity(17);
        LinearLayout.LayoutParams subtitleParams = new LinearLayout.LayoutParams(-1, -2);
        root.addView(subtitle, subtitleParams);
        this.input = new EditText(this);
        this.input.setSingleLine(true);
        this.input.setHint("taffy要你输入flag喵");
        this.input.setTextColor(-1);
        this.input.setHintTextColor(Color.rgb(136, 136, 136));
        LinearLayout.LayoutParams inputParams = new LinearLayout.LayoutParams(-1, -2);
        inputParams.topMargin = 28;
        root.addView(this.input, inputParams);
        Button button = new Button(this);
        button.setText("验证 Flag");
        LinearLayout.LayoutParams buttonParams = new LinearLayout.LayoutParams(-1, -2);
        buttonParams.topMargin = 12;
        root.addView(button, buttonParams);
        this.result = new TextView(this);
        this.result.setTextColor(Color.rgb(255, 190, 90));
        this.result.setTextSize(17.0f);
        this.result.setGravity(17);
        this.result.setPadding(0, 25, 0, 0);
        LinearLayout.LayoutParams resultParams = new LinearLayout.LayoutParams(-1, -2);
        root.addView(this.result, resultParams);
        button.setOnClickListener(new View.OnClickListener() { // from class: ctf.fridagate.MainActivity.1
            @Override // android.view.View.OnClickListener
            public void onClick(View view) {
                boolean accepted = Gate.verify(MainActivity.this.input.getText().toString());
                if (accepted) {
                    MainActivity.this.result.setText("恭喜你喵，你找到taffy的flag了喵");
                    MainActivity.this.result.setTextColor(Color.rgb(100, 230, 150));
                } else {
                    MainActivity.this.result.setText("错误了喵，taffy觉得你很失败喵");
                    MainActivity.this.result.setTextColor(Color.rgb(255, 120, 120));
                }
            }
        });
        FrameLayout container = new FrameLayout(this);
        ImageView background = new ImageView(this);
        background.setImageResource(R.drawable.taffy);
        background.setScaleType(ImageView.ScaleType.CENTER_CROP);
        container.addView(background, new FrameLayout.LayoutParams(-1, -1));
        View overlay = new View(this);
        overlay.setBackgroundColor(1711276032);
        container.addView(overlay, new FrameLayout.LayoutParams(-1, -1));
        container.addView(root, new FrameLayout.LayoutParams(-1, -1));
        setContentView(container);
    }
}
