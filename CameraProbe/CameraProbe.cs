using System;
using System.Collections;
using System.Linq;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading.Tasks;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Android;
using ByteDance.PICO.XR;
using Cam = ByteDance.PICO.XR.PXR_CameraImage;

// V01 is a local preview. No file, network or frame logging path.
public sealed class CameraProbe : MonoBehaviour
{
    public Font font;
    public Material surface;
    TextMesh label;
    GameObject screen;
    Material preview;
    Texture2D tex;
    WebCamTexture android;
    XrCameraIdPICO id;
    bool device, session, streaming, ready, paused, busy;
    int source, frames;
    long last;
    float poll, report;
    byte[] packed;
    string title;
    TcpListener listener;
    TcpClient client;
    string bridgeTag;

    void Status(string value)
    {
        Debug.Log("V01 " + value);
        if(label) label.text = title + "\n" + value;
    }

    IEnumerator Start()
    {
        var head = Camera.main.transform;
        screen = GameObject.CreatePrimitive(PrimitiveType.Quad);
        screen.transform.SetParent(head, false);
        screen.transform.localPosition = new Vector3(0,.05f,1.2f);
        preview = new Material(surface);
        screen.GetComponent<Renderer>().sharedMaterial = preview;
        screen.SetActive(false);
        label = new GameObject("Probe status").AddComponent<TextMesh>();
        label.transform.SetParent(head, false);
        label.transform.localPosition = new Vector3(0,-.46f,1.2f);
        label.font = font;
        label.GetComponent<Renderer>().sharedMaterial = font.material;
        label.fontSize = 86;
        label.characterSize = .005f;
        label.anchor = TextAnchor.MiddleCenter;
        label.alignment = TextAlignment.Center;
        label.color = new Color(.55f,1,.88f);
#if UNITY_ANDROID && !UNITY_EDITOR
        using(var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
        using(var activity = player.GetStatic<AndroidJavaObject>("currentActivity"))
        using(var intent = activity.Call<AndroidJavaObject>("getIntent"))
        {
            source = intent.Call<int>("getIntExtra","cameraIndex",-1);
            bridgeTag = intent.Call<string>("getStringExtra","v01Bridge");
        }
#else
        source = -1;
#endif
        if(!string.IsNullOrEmpty(bridgeTag))
        {
            title="V01   /   PC bridge   /   PS3 Eye";
            yield return new WaitForSecondsRealtime(1);
            ready=true;
            if(!paused) Listen();
            yield break;
        }
        title = source >= 0 ? "V01   /   Android camera " + source : "V01   /   PICO XR camera";
        Status("Checking camera permission");
        yield return new WaitForSecondsRealtime(2);
        if(!Permission.HasUserAuthorizedPermission(Permission.Camera))
        {
            var callbacks = new PermissionCallbacks();
            bool answered = false;
            callbacks.PermissionGranted += _ => answered = true;
            callbacks.PermissionDenied += _ => answered = true;
            Permission.RequestUserPermission(Permission.Camera,callbacks);
            yield return new WaitUntil(()=>answered || Permission.HasUserAuthorizedPermission(Permission.Camera));
        }
        if(!Permission.HasUserAuthorizedPermission(Permission.Camera))
        {
            Status("Permission denied. Enable Camera and restart.");
            yield break;
        }
        ready = true;
        if(!paused) Open();
    }

    static void Check(string step, PxrResult result)
    {
        Debug.Log("V01 "+step+" "+result+" ("+(int)result+")");
        if(result!=PxrResult.SUCCESS) throw new Exception(step+" "+result);
    }

    async void Open()
    {
        if(busy || streaming || android) return;
        busy = true;
        try
        {
            frames=0;
            last=0;
            Status("Enumerating cameras");
            if(source>=0)
            {
                var cams=WebCamTexture.devices;
                Debug.Log("V01 Android devices "+cams.Length+" "+string.Join(", ",cams.Select(c=>c.name)));
                if(source>=cams.Length) throw new Exception("No such Android camera");
                android=new WebCamTexture(cams[source].name,640,480,30);
                android.Play();
                Status("Waiting for Android frames");
                return;
            }
            Check("Enumerate",Cam.GetAvailableCameras(out var ids));
            if(ids==null || ids.Length==0) throw new Exception("No XR cameras");
            Debug.Log("V01 IDs "+string.Join(", ",ids));
            id=ids[0];
            Check("Resolutions",Cam.GetCameraImageResolutionCapability(id,out var resolutions));
            Check("FPS",Cam.GetCameraImageFpsCapability(id,out var rates));
            Check("Formats",Cam.GetCameraImageFormatCapability(id,out var formats));
            Check("Transfers",Cam.GetCameraDataTransferTypeCapability(id,out var transfers));
            Check("Models",Cam.GetCameraCameraModelCapability(id,out var models));
            var size=resolutions.Where(r=>r.width>0 && r.height>0)
                .OrderBy(r=>Math.Abs(r.width-800)).First();
            Debug.Log($"V01 selected {id} {size.width}x{size.height} {rates[0]} {formats[0]} {transfers[0]} {models[0]}");
            Status("Opening PICO camera");
            Check("Device",await Cam.CreateCameraDeviceAsync(id));
            device=true;
            if(!this || paused) { Close(); return; }
            Check("Session",await Cam.CreateCameraCaptureSessionAsync(id,size.width,size.height,
                rates[0],formats[0],transfers[0],models[0]));
            session=true;
            if(!this || paused) { Close(); return; }
            Check("Begin",Cam.BeginCameraCapture(id));
            streaming=true;
            Status("Waiting for XR frames");
        }
        catch(Exception e) { Status(e.Message); Close(); }
        finally { busy=false; }
    }

    // One local connection. An acknowledgement per frame bounds latency.
    async void Listen()
    {
        var server=new TcpListener(IPAddress.Loopback,38491);
        listener=server;
        try
        {
            server.Start(1);
            Status("Waiting for local bridge");
            using var peer=await server.AcceptTcpClientAsync();
            if(server!=listener) return;
            client=peer;
            peer.NoDelay=true;
            using var stream=peer.GetStream();
            var hello=System.Text.Encoding.ASCII.GetBytes("V01 "+bridgeTag+"\n");
            await stream.WriteAsync(hello,0,hello.Length);
            if(server!=listener) return;
            var pixels=new byte[640*480*3];
            tex=new Texture2D(640,480,TextureFormat.RGB24,false);
            var ack=new byte[]{1};
            frames=0;
            while(listener==server)
            {
                int offset=0;
                while(offset<pixels.Length)
                {
                    int count=await stream.ReadAsync(pixels,offset,pixels.Length-offset);
                    if(count==0) throw new EndOfStreamException();
                    offset+=count;
                }
                if(server!=listener) return;
                tex.LoadRawTextureData(pixels);
                tex.Apply(false);
                Show(tex,true);
                await stream.WriteAsync(ack,0,1);
            }
        }
        catch(Exception e)
        {
            if(listener==server && this) Status("Bridge closed "+e.GetType().Name);
        }
        finally
        {
            server.Stop();
            if(listener==server) Close();
        }
    }

    void Show(Texture frame, bool flip)
    {
        float scale=Mathf.Min(1.12f/frame.width,.84f/frame.height);
        screen.transform.localScale=new Vector3(scale*frame.width,scale*frame.height,1);
        preview.SetTexture("_BaseMap",frame);
        preview.SetTextureScale("_BaseMap",new Vector2(1,flip?-1:1));
        preview.SetTextureOffset("_BaseMap",new Vector2(0,flip?1:0));
        screen.SetActive(true);
        frames++;
        if(frames==1 || Time.unscaledTime>=report)
        {
            report=Time.unscaledTime+3;
            Status($"{frame.width} x {frame.height}    /    {frames} frames");
        }
    }

    void Update()
    {
        if(paused || Time.unscaledTime<poll) return;
        poll=Time.unscaledTime+.08f;
        if(android && android.didUpdateThisFrame && android.width>16)
        {
            screen.transform.localRotation=Quaternion.Euler(0,0,-android.videoRotationAngle);
            Show(android,android.videoVerticallyMirrored);
        }
        if(!streaming) return;
        var result=Cam.AcquireCameraImage(id,last,out var handle,out var timestamp);
        if(result!=PxrResult.SUCCESS)
        {
            if(Time.unscaledTime>=report) { Status("Acquire "+result); report=Time.unscaledTime+3; }
            return;
        }
        try
        {
            last=timestamp;
            var read=Cam.GetCameraImageData(id,handle,out var raw);
            if(read!=PxrResult.SUCCESS) throw new Exception("Read "+read);
            if(frames==0) Debug.Log($"V01 buffer {raw.width}x{raw.height} stride={raw.stride} pixel={raw.pixelStride} bpp={raw.bytesPerPixel} bytes={raw.bufferSize}");
            int w=(int)raw.width,h=(int)raw.height,row=checked(w*4),stride=(int)raw.stride;
            if(w<=0 || h<=0 || stride<row || raw.pixelStride!=4 || raw.buffer==IntPtr.Zero ||
               (long)stride*(h-1)+row>raw.bufferSize) throw new Exception("Invalid RGBA buffer");
            if(!tex) tex=new Texture2D(w,h,TextureFormat.RGBA32,false);
            if(w!=tex.width || h!=tex.height) throw new Exception("Resolution changed");
            if(stride==row) tex.LoadRawTextureData(raw.buffer,checked(row*h));
            else
            {
                packed ??= new byte[checked(row*h)];
                for(int y=0;y<h;y++) Marshal.Copy(IntPtr.Add(raw.buffer,y*stride),packed,y*row,row);
                tex.LoadRawTextureData(packed);
            }
            tex.Apply(false);
            Show(tex,true);
        }
        catch(Exception e) { Status(e.Message); streaming=false; }
        finally
        {
            var release=Cam.ReleaseCameraImage(id,handle);
            if(release!=PxrResult.SUCCESS){Status("Release "+release); streaming=false;}
            if(!streaming){Cam.EndCameraCapture(id); Close();}
        }
    }

    void Close()
    {
        var server=listener;
        listener=null;
        server?.Stop();
        client?.Close();
        client=null;
        if(screen) screen.SetActive(false);
        if(android){android.Stop();Destroy(android);android=null;}
        if(streaming) Debug.Log("V01 End "+Cam.EndCameraCapture(id));
        if(session) Debug.Log("V01 DestroySession "+Cam.DestroyCameraCaptureSession(id));
        if(device) Debug.Log("V01 DestroyDevice "+Cam.DestroyCameraDevice(id));
        device=session=streaming=false;
        if(tex){Destroy(tex);tex=null;}
        packed=null;
    }
    void OnApplicationPause(bool value)
    {
        paused=value;
        if(!ready || busy) return;
        if(value) Close();
        else if(!string.IsNullOrEmpty(bridgeTag)) Listen();
        else Open();
    }
    void OnDestroy(){if(!busy) Close(); if(preview) Destroy(preview);}
}
