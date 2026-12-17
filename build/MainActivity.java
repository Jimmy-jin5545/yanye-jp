package com.buxue.riyu;

import android.app.Activity;
import android.content.ContentValues;
import android.content.Context;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

public class MainActivity extends Activity {

    private WebView web;
    private File userDir;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        /* 方向锁定：背单词只做竖屏，转横屏会把卡片与底部按钮挤乱 */
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT);

        /* 允许 adb 通过 CDP 调试 WebView，仅本机 USB 可达（发版前可关） */
        WebView.setWebContentsDebuggingEnabled(true);

        userDir = new File(getExternalFilesDir(null), "users");
        if (!userDir.exists()) userDir.mkdirs();

        FrameLayout root = new FrameLayout(this);
        web = new WebView(this);
        root.addView(web, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(root);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        if (Build.VERSION.SDK_INT >= 26) s.setSafeBrowsingEnabled(false);

        web.setBackgroundColor(Color.parseColor("#F7F5F0"));
        web.setWebViewClient(new WebViewClient());
        web.setWebChromeClient(new WebChromeClient());

        web.addJavascriptInterface(new FilesBridge(), "AndroidFiles");
        web.addJavascriptInterface(new ChromeBridge(), "AndroidChrome");

        // 屏幕常亮，背单词时不会黑屏
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    public void onBackPressed() {
        // 交给网页自己处理返回（页面内导航），网页不处理时退出
        web.evaluateJavascript(
                "(function(){try{return !!(window.__onBack && window.__onBack());}catch(e){return false;}})()",
                value -> {
                    if (!"true".equals(value)) {
                        finish();
                    }
                });
    }

    /* ---------------- 用户数据文件桥 ---------------- */

    private class FilesBridge {

        private File fileOf(String name) {
            String n = (name == null ? "" : name).replace("\\", "_").replace("/", "_");
            return new File(userDir, n);
        }

        @JavascriptInterface
        public String read(String name) {
            File f = fileOf(name);
            if (!f.exists()) return null;
            try {
                java.io.FileInputStream in = new java.io.FileInputStream(f);
                java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                byte[] buf = new byte[8192];
                int len;
                while ((len = in.read(buf)) > 0) bos.write(buf, 0, len);
                in.close();
                return new String(bos.toByteArray(), "UTF-8");
            } catch (Exception e) {
                return null;
            }
        }

        @JavascriptInterface
        public boolean write(String name, String content) {
            File f = fileOf(name);
            try {
                if (!userDir.exists()) userDir.mkdirs();
                FileOutputStream out = new FileOutputStream(f);
                out.write(content.getBytes("UTF-8"));
                out.flush();
                out.close();
                return true;
            } catch (Exception e) {
                return false;
            }
        }

        @JavascriptInterface
        public boolean remove(String name) {
            File f = fileOf(name);
            return f.exists() && f.delete();
        }

        @JavascriptInterface
        public String dirPath() {
            return userDir.getAbsolutePath();
        }

        /** 把账号文件复制到公共 Download/言叶/，方便换手机时拷走 */
        @JavascriptInterface
        public boolean copyToDownload(String name) {
            File src = fileOf(name);
            if (!src.exists()) return false;
            try {
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    v.put(MediaStore.MediaColumns.MIME_TYPE, "application/json");
                    v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/言叶");
                    Uri uri = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                    if (uri == null) return false;
                    OutputStream os = getContentResolver().openOutputStream(uri);
                    if (os == null) return false;
                    copy(src, os);
                    return true;
                } else {
                    File dir = new File(Environment.getExternalStoragePublicDirectory(
                            Environment.DIRECTORY_DOWNLOADS), "言叶");
                    if (!dir.exists()) dir.mkdirs();
                    File dst = new File(dir, name);
                    FileOutputStream os = new FileOutputStream(dst);
                    copy(src, os);
                    return true;
                }
            } catch (Exception e) {
                return false;
            }
        }

        private void copy(File src, OutputStream os) throws IOException {
            InputStream in = new java.io.FileInputStream(src);
            byte[] buf = new byte[8192];
            int len;
            while ((len = in.read(buf)) > 0) os.write(buf, 0, len);
            in.close();
            os.flush();
            os.close();
        }
    }

    /* ---------------- 状态栏 / 导航栏配色桥 ---------------- */

    private class ChromeBridge {

        @JavascriptInterface
        public void setBars(final String bg, final boolean dark) {
            runOnUiThread(() -> {
                try {
                    Window w = getWindow();
                    int color = Color.parseColor(bg);
                    w.setStatusBarColor(color);
                    w.setNavigationBarColor(color);
                    int flags = 0;
                    if (Build.VERSION.SDK_INT >= 30) {
                        android.view.WindowInsetsController c = w.getInsetsController();
                        if (c != null) {
                            int mask = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS
                                    | android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                            c.setSystemBarsAppearance(dark ? mask : 0, mask);
                        }
                    } else {
                        flags = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                        if (Build.VERSION.SDK_INT >= 26) flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                        flags |= View.SYSTEM_UI_FLAG_LAYOUT_STABLE;
                        w.getDecorView().setSystemUiVisibility(flags);
                    }
                } catch (Exception ignored) {
                }
            });
        }
    }
}
