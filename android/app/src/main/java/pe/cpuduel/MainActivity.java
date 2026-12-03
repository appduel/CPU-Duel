package pe.cpuduel;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Insets;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.WindowInsets;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.Locale;

/** Online first with an independent, bundled copy; no file:// permissions or JS bridge. */
public final class MainActivity extends Activity {
    private static final int BG = 0xff09121d;
    private static final String LOCAL_HOST = "appassets.androidplatform.net";
    private static final String LOCAL_URL = "https://"+LOCAL_HOST+"/assets/index.html";
    private WebView web;
    private TextView status;
    private Button retry;
    private boolean offline, ready, destroyed;
    private String onlineUrl;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable timeout = () -> { if (!ready && !offline && !destroyed) loadOffline(); };

    private String tr(String es, String pt, String en) {
        String lang = Locale.getDefault().getLanguage();
        return "pt".equals(lang) ? pt : "en".equals(lang) ? en : es;
    }

    @Override public void onCreate(Bundle savedState) {
        super.onCreate(savedState);
        onlineUrl = getString(pe.cpuduel.R.string.online_url);
        LinearLayout root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL); root.setBackgroundColor(BG);
        if (Build.VERSION.SDK_INT >= 35) root.setOnApplyWindowInsetsListener((view,insets) -> {
            Insets bars = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            view.setPadding(bars.left,bars.top,bars.right,bars.bottom); return insets;
        });
        else { getWindow().setStatusBarColor(BG); getWindow().setNavigationBarColor(BG); }
        LinearLayout bar = new LinearLayout(this); bar.setPadding(12,0,12,0); bar.setGravity(android.view.Gravity.CENTER_VERTICAL);
        status = new TextView(this); status.setTextColor(0xffdfeaf3); status.setTextSize(13);
        bar.addView(status,new LinearLayout.LayoutParams(0,-2,1));
        Button saved = new Button(this); saved.setText(tr("Sin internet","Sem internet","Offline")); saved.setTextSize(12);
        saved.setOnClickListener(v -> loadOffline()); bar.addView(saved);
        retry = new Button(this); retry.setTextSize(12); retry.setText(tr("Conectar","Conectar","Connect"));
        retry.setOnClickListener(v -> { if(hasInternet()) loadOnline(); else Toast.makeText(this,tr("No hay conexión disponible.","Sem conexão disponível.","No connection available."),Toast.LENGTH_SHORT).show(); }); bar.addView(retry);
        root.addView(bar);
        web = new WebView(this); web.setBackgroundColor(BG);
        WebSettings settings = web.getSettings(); settings.setJavaScriptEnabled(true); settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false); settings.setAllowContentAccess(false); settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setGeolocationEnabled(false); settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri uri=request.getUrl(); if(!LOCAL_HOST.equals(uri.getHost())) return null;
                String path=uri.getPath();
                if(path==null || !path.startsWith("/assets/") || path.contains("..") || !"GET".equals(request.getMethod())) return missing();
                String file=path.substring(8);
                String mime=file.endsWith(".html")?"text/html":file.endsWith(".json")?"application/json":file.endsWith(".css")?"text/css":file.endsWith(".js")?"text/javascript":file.endsWith(".jpg")||file.endsWith(".jpeg")?"image/jpeg":file.endsWith(".pdf")?"application/pdf":file.endsWith(".png")?"image/png":file.endsWith(".webp")?"image/webp":file.endsWith(".svg")?"image/svg+xml":"application/octet-stream";
                try { return new WebResourceResponse(mime,"UTF-8",getAssets().open(file)); }
                catch(IOException e) { return missing(); }
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri=request.getUrl();
                if(isInternal(uri) && !uri.getPath().endsWith(".apk")) return false;
                String scheme=uri.getScheme();
                if("https".equals(scheme)||"http".equals(scheme)||"mailto".equals(scheme)) openExternal(uri);
                return true;
            }
            @Override public void onPageFinished(WebView view,String url) {
                if(destroyed) return;
                if((offline && url.startsWith(LOCAL_URL)) || (!offline && url.startsWith(onlineUrl))) {
                    ready=true; handler.removeCallbacks(timeout);
                    status.setText(offline?tr("Copia interna · v1.0","Cópia interna · v1.0","Bundled copy · v1.0"):tr("En línea · CPU Duel","Online · CPU Duel","Online · CPU Duel"));
                }
            }
            @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e) { if(r.isForMainFrame()&&!offline) loadOffline(); }
            @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse e) { if(r.isForMainFrame()&&e.getStatusCode()>=400&&!offline) loadOffline(); }
            // WebView's default SSL handling cancels invalid certificates; it is never bypassed.
        });
        web.setDownloadListener((url,ua,disposition,mime,size) -> { Uri uri=Uri.parse(url); if("https".equals(uri.getScheme())) openExternal(uri); });
        root.addView(web,new LinearLayout.LayoutParams(-1,0,1)); setContentView(root);
        if(hasInternet()) loadOnline(); else loadOffline();
        if(Build.VERSION.SDK_INT>=33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0,this::handleBack);
    }

    private WebResourceResponse missing() { WebResourceResponse r=new WebResourceResponse("text/plain","UTF-8",new ByteArrayInputStream(new byte[0])); r.setStatusCodeAndReasonPhrase(404,"Not Found"); return r; }
    private boolean isInternal(Uri uri) {
        if(!"https".equals(uri.getScheme()) || uri.getUserInfo()!=null) return false;
        if(LOCAL_HOST.equals(uri.getHost())) return uri.getPath()!=null&&uri.getPath().startsWith("/assets/");
        Uri base=Uri.parse(onlineUrl);return base.getHost().equals(uri.getHost())&&uri.getPath()!=null&&uri.getPath().startsWith(base.getPath());
    }
    private boolean hasInternet() {
        ConnectivityManager m=(ConnectivityManager)getSystemService(CONNECTIVITY_SERVICE); Network n=m==null?null:m.getActiveNetwork();
        NetworkCapabilities c=n==null?null:m.getNetworkCapabilities(n);
        return c!=null&&c.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)&&c.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);
    }
    private void loadOnline() { if(destroyed)return;offline=false;ready=false;web.stopLoading();handler.removeCallbacks(timeout);status.setText(tr("Conectando…","Conectando…","Connecting…"));web.loadUrl(onlineUrl);handler.postDelayed(timeout,10000); }
    private void loadOffline() { if(destroyed)return;offline=true;ready=false;web.stopLoading();handler.removeCallbacks(timeout);status.setText(tr("Abriendo copia interna…","Abrindo cópia interna…","Opening bundled copy…"));web.loadUrl(LOCAL_URL); }
    private void openExternal(Uri uri) { try { startActivity(new Intent("mailto".equals(uri.getScheme())?Intent.ACTION_SENDTO:Intent.ACTION_VIEW,uri)); } catch(ActivityNotFoundException e) {Toast.makeText(this,tr("No hay una aplicación compatible.","Nenhum aplicativo compatível.","No compatible app installed."),Toast.LENGTH_SHORT).show();} }
    private void handleBack() { web.evaluateJavascript("typeof window.dueloBack==='function' && window.dueloBack()",handled->{if(!"true".equals(handled))finish();}); }
    @Override public void onBackPressed() { handleBack(); }
    @Override protected void onDestroy() { destroyed=true;handler.removeCallbacksAndMessages(null);web.stopLoading();web.destroy();super.onDestroy(); }
}
