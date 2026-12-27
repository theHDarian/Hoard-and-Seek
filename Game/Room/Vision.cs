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
    public static Finding Decode(Brief request,string[]? parts)
    {
        if(parts is not [string name,string value,string colour])return default;
        if(request>=Brief.Shield)return Festival.Shape(request,name,value,colour);
        if(value=="retry")return new Finding("",null,"",retry:true);
        if(name is not ("cup" or "mug" or "glass" or "book" or "bottle" or "jar" or "box" or "bag"
           or "package" or "sponge" or "ball" or "cable" or "can" or "controller" or "device" or "toy"
           or "pen" or "lid" or "treasure"))return default;
        if(colour is not ("red" or "blue" or "green" or "yellow" or "other" or "white" or "grey" or
           "black" or "brown" or "orange" or "pink" or "purple" or "beige" or "teal" or "clear"))return default;
        Grade? grade=value switch{"strong"=>Grade.Strong,"partial"=>Grade.Partial,"absent"=>Grade.Absent,_=>null};
        return new Finding(name,grade,colour,icon:"seal"+colour);
    }
    public async Task Evaluate(Council c,int seat,int round,Guid id,Brief request,byte[] rgb)
    {
        Finding result=default;
        try{
            if(Pigment.Quality(rgb)!=null){result=new Finding("",null,"",retry:true);return;}
            if(!await gate.WaitAsync(5000)) return;
            try{
                if(State!="ready")return;
                using var budget=new CancellationTokenSource(6000);
                var input=worker.StandardInput.BaseStream;
                await input.WriteAsync(new byte[]{request>=Brief.Shield?(byte)4:(byte)request},budget.Token);
                await input.WriteAsync(rgb,budget.Token);
                await input.FlushAsync(budget.Token);
                var line=await worker.StandardOutput.ReadLineAsync(budget.Token);
                var parts=JsonSerializer.Deserialize<string[]>(line??"[]");
                result=Decode(request,parts);
            }catch{Disable();}
            finally{gate.Release();}
        }finally{
            Array.Clear(rgb);
            lock(c) c.Finish(seat,round,id,Environment.TickCount64,result);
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
