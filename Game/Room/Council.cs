#nullable enable
using Hoard;
using System.Security.Cryptography;

// All operations run under the room lock. Inference always runs outside it.
sealed class Council
{
    public const int Duration = (int)Round.Limit * 1000;
    public const int JudgeWait = 12000;
    public readonly string Code = Convert.ToHexString(RandomNumberGenerator.GetBytes(5));
    public readonly string?[] Keys = new string?[2];
    public readonly int[] Bank = [0,0];
    readonly bool[] ready = [false,false];
    readonly HashSet<Guid>[] seen = [[],[]];
    readonly Entry?[] entries = new Entry?[2];
    readonly Score[] awards = new Score[2];
    readonly string?[] notices = new string?[2];
    public int Number {get;private set;}
    public long Start {get;private set;}
    public long Reveal {get;private set;} = -1;
    public Tone Target => (Tone)(Math.Max(0,Number-1)%4);
    public long Deadline => Start+Duration;
    public string Phase(long now) => Number==0 ? "lobby" : Reveal>=0 ?
        (now<Reveal+4800 ? "reveal" : "award") :
        now<Start ? "brief" : now<=Deadline ? "hunt" : "judging";

    // A private observation has no points. Only the joint reveal creates scores.
    sealed record Entry(Guid Id,long At,string Label,Grade? Value,string Status,string Colour);
    static Entry Skip(string why) => new(Guid.Empty,0,"",null,why,"");
    public string Join(string code)
    {
        int seat=Array.IndexOf(Keys,null);
        if(code!=Code || seat<0) throw new InvalidOperationException("Room unavailable");
        return Keys[seat]=Convert.ToHexString(RandomNumberGenerator.GetBytes(24));
    }
    public void Ready(int seat,int round,long now)
    {
        Advance(now);
        if(Number!=round || Phase(now) is not ("lobby" or "award")) return;
        ready[seat]=true;
        if(!ready.All(x=>x)) return;
        Number++;
        Start=now+3000;
        Reveal=-1;
        Array.Clear(ready);
        Array.Clear(entries);
        Array.Clear(awards);
        Array.Clear(notices);
        foreach(var ids in seen) ids.Clear();
    }
    // Accept a complete request on the deadline. Client clocks never enter the ledger.
    public bool Lock(int seat,int round,Guid id,long now,bool pass=false)
    {
        Advance(now);
        if(round!=Number || Phase(now)!="hunt" || entries[seat]!=null ||
            id==Guid.Empty || !seen[seat].Add(id)) return false;
        notices[seat]=null;
        entries[seat]=pass ? Skip("Passed") : new(id,now-Start,"",null,"Pending","");
        Advance(now);
        return true;
    }
    public void Finish(int seat,int round,Guid id,long now,string label,Grade? grade,string colour,bool retry=false)
    {
        Advance(now);
        if(Number!=round || entries[seat] is not {Status:"Pending"} item || item.Id!=id) return;
        if(retry && now<=Deadline){
            entries[seat]=null;
            notices[seat]="No clear view. Try another angle or pass.";
        } else if(grade is Grade g && Enum.IsDefined(g) && label.Length is >0 and <=32){
            entries[seat]=item with {Label=label,Value=g,Status=g.ToString(),Colour=colour};
        } else entries[seat]=Skip(retry ? "Unclear" : "Judge unavailable");
        Advance(now);
    }
    public void Advance(long now)
    {
        if(Number==0 || Reveal>=0) return;
        for(int i=0;i<2;i++){
            if(entries[i]==null && now>Deadline) entries[i]=Skip("Time up");
            if(entries[i] is {Status:"Pending"} p && now>=Start+p.At+JudgeWait)
                entries[i]=Skip("Judge unavailable");
        }
        if(entries.Any(e=>e==null || e.Status=="Pending")) return;
        Reveal=now;
        for(int i=0;i<2;i++){
            var entry=entries[i]!;
            if(entry.Value is Grade g) awards[i]=new Score(entry.At/1000d,g);
            Bank[i]+=awards[i].Gold;
        }
    }
    public object View(int seat,long now)
    {
        Advance(now);
        var phase=Phase(now);
        var players=Enumerable.Range(0,2).Select(i=>{
            var item=entries[i];
            bool show=Reveal>=0 && now>=Reveal+2400*i;
            var score=show ? awards[i] : default;
            return new {
                joined=Keys[i]!=null, ready=ready[i], locked=item!=null,
                pending=i==seat && item?.Status=="Pending",
                bank=Bank[i]-(Reveal>=0 && phase!="award" ? awards[i].Gold : 0),
                offering=show ? new {item!.Label,item.Status,item.Colour,score.Match,score.Speed,score.Gold} : null
            };
        }).ToArray();
        return new {code=Code,seat,round=Number,phase,players,notice=notices[seat],
            prompt=Number==0 ? "" : Target.ToString(),
            left=phase=="brief" ? Start-now : phase=="hunt" ? Deadline-now : 0};
    }
}
