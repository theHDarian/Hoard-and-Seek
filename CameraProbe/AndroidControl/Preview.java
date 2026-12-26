package com.hoardseek.control;
import android.app.Activity;
import android.hardware.Camera;
import android.view.*;
import android.widget.*;
import android.os.Bundle;
import android.util.Log;

// Small independent control for emulator guest camera routing, no XR dependencies.
@SuppressWarnings("deprecation")
public final class Preview extends Activity implements SurfaceHolder.Callback {
    Camera cam;
    SurfaceHolder holder;
    TextView status;
    boolean active;
    int frames;
    void note(String msg) { Log.i("V01Control", msg); status.setText("  Android front camera   /   "+msg+"  "); }
    public void onCreate(Bundle state) {
        super.onCreate(state);
        FrameLayout layout=new FrameLayout(this);
        SurfaceView view=new SurfaceView(this);
        layout.addView(view,new FrameLayout.LayoutParams(-1,-1));
        status=new TextView(this);
        status.setTextSize(22);
        status.setBackgroundColor(0xcc102242);
        status.setTextColor(0xffadffe1);
        layout.addView(status,new FrameLayout.LayoutParams(-2,-2,Gravity.CENTER_HORIZONTAL|Gravity.TOP));
        view.getHolder().addCallback(this);
        setContentView(layout);
        if(checkSelfPermission("android.permission.CAMERA")!=0)
            requestPermissions(new String[]{"android.permission.CAMERA"},1);
    }
    public void onRequestPermissionsResult(int n,String[] permissions,int[] results){
        super.onRequestPermissionsResult(n,permissions,results);
        if(results.length>0 && results[0]==0) open(); else note("Camera permission declined");
    }
    void open() {
        if(!active || holder==null || cam!=null || checkSelfPermission("android.permission.CAMERA")!=0)return;
        try {
            Camera.CameraInfo info=new Camera.CameraInfo();
            for(int i=0;i<Camera.getNumberOfCameras();i++){
                Camera.getCameraInfo(i,info);
                if(info.facing!=Camera.CameraInfo.CAMERA_FACING_FRONT)continue;
                cam=Camera.open(i);
                Camera.Parameters p=cam.getParameters();
                for(Camera.Size s:p.getSupportedPreviewSizes())if(s.width==640 && s.height==480){
                    p.setPreviewSize(640,480);cam.setParameters(p);break;
                }
                Camera.Size sz=cam.getParameters().getPreviewSize();
                String desc="ID "+i+"   "+sz.width+"x"+sz.height;
                note(desc+"   waiting");
                cam.setPreviewDisplay(holder);
                cam.setErrorCallback((e,c)->note("Camera error "+e));
                frames=0;
                cam.setPreviewCallback((data,c)->{
                    if(data!=null && ++frames%90==1)note(desc+"   "+frames+" frames");
                });
                cam.startPreview();
                return;
            }
            note("No front camera");
        }catch(Exception ex){note(ex.toString());close();}
    }
    void close(){ if(cam!=null){cam.setPreviewCallback(null);cam.stopPreview();cam.release();cam=null;} }
    protected void onResume(){super.onResume();active=true;open();}
    protected void onPause(){active=false;close();super.onPause();}
    public void surfaceCreated(SurfaceHolder h){holder=h;open();}
    public void surfaceChanged(SurfaceHolder h,int f,int w,int y){}
    public void surfaceDestroyed(SurfaceHolder h){holder=null;close();}
}
