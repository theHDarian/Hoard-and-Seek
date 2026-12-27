#nullable enable
using System.Diagnostics;
using System.Text.Json;
using Hoard;

sealed class Vision : IDisposable
{
    readonly SemaphoreSlim gate=new(1);
    readonly Process worker;
    public volatile string State="loading";
    public Vision()
    {
        var info=new ProcessStartInfo("python"){
            UseShellExecute=false, CreateNoWindow=true,
            RedirectStandardInput=true, RedirectStandardOutput=true,
            RedirectStandardError=true
        };
        info.ArgumentList.Add("-B");
        info.ArgumentList.Add("../Host/room_judge.py");
        worker=Process.Start(info)!;
        worker.BeginErrorReadLine();
        _=Warm();
    }
    async Task Warm()
    {
        try{
            if(await worker.StandardOutput.ReadLineAsync().WaitAsync(TimeSpan.FromMinutes(5))!="ready")
                throw new IOException();
            State="ready";
        }catch{Disable();}
    }
    void Disable()
    {
        State="offline";
        try{worker.Kill(true);}catch(InvalidOperationException){}
    }
    public async Task Evaluate(Council c,int seat,int round,Guid id,Tone target,byte[] rgb)
    {
        string label="",tone="";
        Grade? grade=null;
        bool retry=false;
        try{
            if(Pigment.Quality(rgb)!=null){retry=true;return;}
            if(!await gate.WaitAsync(5000)) return;
            try{
                if(State!="ready")return;
                using var budget=new CancellationTokenSource(6000);
                var input=worker.StandardInput.BaseStream;
                await input.WriteAsync(new byte[]{(byte)target},budget.Token);
                await input.WriteAsync(rgb,budget.Token);
                await input.FlushAsync(budget.Token);
                var line=await worker.StandardOutput.ReadLineAsync(budget.Token);
                var parts=JsonSerializer.Deserialize<string[]>(line??"[]");
                if(parts is not [string name,string value,string colour]) return;
                retry=value=="retry";
                label=name;
                tone=colour;
                grade=value switch{"strong"=>Grade.Strong,"partial"=>Grade.Partial,"absent"=>Grade.Absent,_=>null};
            }catch{Disable();}
            finally{gate.Release();}
        }finally{
            Array.Clear(rgb);
            lock(c) c.Finish(seat,round,id,Environment.TickCount64,label,grade,tone,retry);
        }
    }
    public void Dispose()
    {
        try{
            worker.StandardInput.Close();
            if(!worker.WaitForExit(2000))Disable();
        }catch{Disable();}
        worker.Dispose();
    }
}
