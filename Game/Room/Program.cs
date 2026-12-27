#nullable enable
using Hoard;
using System.Text.Json;
using System.Text.Json.Serialization;

if(args.Contains("--check")){RoomChecks.Run();return;}
var builder=WebApplication.CreateBuilder(Array.Empty<string>());
builder.Logging.ClearProviders();
var port=args.Contains("--test") ? 0 : 38496;
var practice=args.Contains("--practice");
const int guestPort=38497;
var local=$"http://127.0.0.1:{port}";
if(practice)builder.WebHost.UseUrls(local,$"http://127.0.0.1:{guestPort}");
else builder.WebHost.UseUrls(local);
builder.WebHost.ConfigureKestrel(o=>o.Limits.MaxRequestBodySize=Pigment.Bytes);
var app=builder.Build();
using var vision=args.Contains("--vision") ? new Vision() : null;
var rooms=new Dictionary<string,(Council room,long seen)>();
var options=new JsonSerializerOptions(JsonSerializerDefaults.Web){
    UnmappedMemberHandling=JsonUnmappedMemberHandling.Disallow};
app.Use(async(ctx,next)=>{
    if(ctx.Request.Host.Host!="127.0.0.1" && ctx.Request.Host.Host!="localhost"){
        ctx.Response.StatusCode=403;return;
    }
    ctx.Response.Headers["Cache-Control"]="no-store";
    ctx.Response.Headers["Referrer-Policy"]="no-referrer";
    ctx.Response.Headers["Content-Security-Policy"]="default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'";
    ctx.Response.Headers["Permissions-Policy"]=practice?"camera=(), microphone=()":"camera=(self), microphone=()";
    await next();
});
app.UseDefaultFiles();
app.UseStaticFiles();
app.MapGet("/hunter.png",()=>Results.File(Path.GetFullPath("../Assets/Art/Hunter.png"),"image/png"));
app.MapGet("/mode",(HttpContext ctx)=>Results.Json(new {practice,guest=practice && ctx.Connection.LocalPort==guestPort}));
app.MapPost("/room",async (HttpRequest req)=>{
    // Require a custom header. Cross-origin browser requests have no CORS permission.
    if(req.Headers["X-Council"]!="1" || req.ContentLength is not >0) return Results.BadRequest();
    bool photo=req.ContentType=="application/octet-stream";
    bool guest=practice && req.HttpContext.Connection.LocalPort==guestPort;
    if(practice && photo)return Results.StatusCode(403);
    Move? move;
    byte[]? frame=null;
    try{
        if(photo){
            if(req.ContentLength!=Pigment.Bytes || vision?.State!="ready") return Results.BadRequest();
            move=JsonSerializer.Deserialize<Move>(req.Headers["X-Move"].ToString(),options);
            if(move?.Action!="photo")return Results.BadRequest();
            frame=new byte[Pigment.Bytes];
            await req.Body.ReadExactlyAsync(frame,req.HttpContext.RequestAborted);
        }else{
            if(req.ContentLength>1024 || !req.HasJsonContentType())return Results.BadRequest();
            move=await req.ReadFromJsonAsync<Move>(options);
            if(move==null || move.Action=="photo") return Results.BadRequest();
        }
    }catch(JsonException){return Results.BadRequest();}
    if(guest && move.Action is not ("join" or "view" or "ready" or "sample" or "pass"))
        return Results.StatusCode(403);
    Council room;
    long stamp=Environment.TickCount64;
    lock(rooms){
        foreach(var k in rooms.Where(p=>stamp-p.Value.seen>1800000).Select(p=>p.Key).ToArray()) rooms.Remove(k);
        if(move.Action=="create"){
            if(rooms.Count>=16)return Results.StatusCode(429);
            room=new Council();
        }else if(move.Code==null || !rooms.TryGetValue(move.Code,out var found))return Results.NotFound();
        else room=found.room;
        rooms[room.Code]=(room,stamp);
    }
    lock(room){
        var now=Environment.TickCount64;
        string? key=null;
        if(move.Action is "create" or "join"){
            try{ key=room.Join(room.Code); }
            catch(InvalidOperationException){return Results.Conflict();}
        }
        var token=key??move.Token;
        int seat=token==null ? -1 : Array.IndexOf(room.Keys,token);
        if(seat<0)return Results.Unauthorized();
        if(guest && seat!=1)return Results.StatusCode(403);
        switch(move.Action){
            case "create":case "join":case "view":break;
            case "ready":room.Ready(seat,move.Round,now);break;
            case "pass":room.Lock(seat,move.Round,move.Id,now,true);break;
            case "swatch":
                if(!practice || move.Item is <0 or >=4 || vision?.State!="ready")return Results.BadRequest();
                if(room.Lock(seat,move.Round,move.Id,now))
                    _=vision.Evaluate(room,seat,move.Round,move.Id,room.Target,Samples.Swatch(move.Item));
                break;
            case "photo":
                if(room.Lock(seat,move.Round,move.Id,now))
                    _=vision!.Evaluate(room,seat,move.Round,move.Id,room.Target,frame!);
                else Array.Clear(frame!);
                break;
            case "sample":
                if(move.Item is <0 or >=4)return Results.BadRequest();
                var item=Samples.Get(move.Item);
                if(room.Lock(seat,move.Round,move.Id,now))
                    room.Finish(seat,move.Round,move.Id,now,item.label,
                        item.tone==room.Target ? Grade.Strong :
                        item.extra==room.Target ? Grade.Partial : Grade.Absent,item.tone.ToString().ToLowerInvariant());
                break;
            default:return Results.BadRequest();
        }
        return Results.Json(new {key,state=room.View(seat,now),practice,vision=vision?.State??"off"});
    }
});
await app.StartAsync();
foreach(var url in app.Urls)Console.WriteLine(url);
await app.WaitForShutdownAsync();

record Move(string Action,string? Code=null,string? Token=null,int Round=0,Guid Id=default,int Item=-1);
static class Samples
{
    // Practice accepts only an index. Reconstruct the controller's centred sample locally.
    public static byte[] Swatch(int item)
    {
        byte[][] tones=[[218,35,43],[34,84,207],[22,156,55],[241,210,28]];
        var rgb=new byte[Pigment.Bytes];
        Array.Fill(rgb,(byte)140);
        for(int y=64;y<320;y++)for(int x=64;x<320;x++)
            tones[item].CopyTo(rgb,(384*y+x)*3);
        return rgb;
    }
    public static (string label,Tone tone,Tone extra) Get(int item)=>item switch{
        0=>("Ruby apple",Tone.Red,Tone.Other),
        1=>("Sapphire mug",Tone.Blue,Tone.Red),
        2=>("Jade book",Tone.Green,Tone.Blue),
        3=>("Golden crown",Tone.Yellow,Tone.Green),
        _=>throw new ArgumentException()
    };
}
