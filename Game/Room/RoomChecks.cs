#nullable enable
using Hoard;
using System.Text.Json;

static class RoomChecks
{
    public static void Run()
    {
        string Show(Snapshot s)=>JsonSerializer.Serialize(s,new JsonSerializerOptions{IncludeFields=true});
        int count=0;
        void Check(bool condition,string title){
            if(!condition)throw new Exception(title);
            count++;
        }
        var r=new Council();
        r.Join(r.Code);r.Join(r.Code);
        r.Ready(0,0,0);r.Ready(1,0,0);
        long t=r.Start;
        Guid a=Guid.NewGuid(), b=Guid.NewGuid();
        Check(!r.Lock(0,1,a,t-1),"No early offer");
        Check(r.Lock(0,1,a,t+12000),"Lock");
        Check(!r.Lock(0,1,a,t+12001) && !r.Lock(0,1,b,t+12002),"Duplicate or replacement");
        r.Finish(0,1,a,t+20000,new Finding("apple",Grade.Strong,"red"));
        Check(r.Reveal<0 && r.Bank.All(total=>total==0),"Private inspection never awards early");
        Check(!Show(r.View(1,t+21000)).Contains("apple"),"Hidden");
        Check(r.Lock(1,1,b,r.Deadline),"Inclusive deadline");
        r.Finish(1,1,b,r.Deadline+5000,new Finding("jar",Grade.Partial,"blue"));
        Check(r.Bank.SequenceEqual(new[]{92,40}),"Delay independent");
        var reveal=Show(r.View(0,r.Reveal));
        Check(reveal.Contains("apple") && !reveal.Contains("jar") && !reveal.Contains("40,"),"Reveal one at a time");
        r.Finish(1,1,b,r.Reveal+1,new Finding("jar",Grade.Strong,"blue"));
        Check(r.Bank[1]==40,"One award");
        t=r.Reveal+5000;
        r.Ready(0,1,t);r.Ready(1,1,t);
        Check(!r.Lock(0,1,a,r.Start),"Stale round");
        Check(r.Lock(0,2,a,r.Start),"New round");
        r.Finish(0,2,a,r.Start+1,new Finding("",null,"",retry:true));
        Check(!r.Lock(0,2,a,r.Start+2) && r.Lock(0,2,b,r.Start+3),"Retry uses fresh ID");
        r.Finish(0,2,b,r.Start+4,new Finding("cup",Grade.Strong,"blue"));
        Check(!r.Lock(1,2,b,r.Deadline+1) && r.Bank[0]==192,"Late or disconnected friend");
        t=r.Reveal+5000;
        r.Ready(0,2,t);r.Ready(1,2,t);
        r.Lock(0,3,a,r.Start,true);r.Lock(1,3,b,r.Start);
        r.Finish(1,3,b,r.Start+Council.JudgeWait,new Finding("toy",Grade.Strong,"green"));
        Check(Show(r.View(1,r.Reveal+5000)).Contains("Judge unavailable") &&
              r.Bank.SequenceEqual(new[]{192,40}),"Timeout and pass");
        // Synthetic observations from the four study cases, without crops.
        foreach(var example in new (string[] facts,Grade shield,Grade wand)[]{
            (["slender","filled","yes"],Grade.Absent,Grade.Strong),
            (["broad","open","yes"],Grade.Partial,Grade.Partial),
            (["slender","filled","yes"],Grade.Absent,Grade.Strong),
            (["broad","filled","no"],Grade.Strong,Grade.Absent)
        }){
            var shield=Vision.Decode(Brief.Shield,example.facts);
            var wand=Vision.Decode(Brief.Wand,example.facts);
            Check(shield.Value==example.shield && wand.Value==example.wand &&
                  shield.Line!=wand.Line,"Same silhouette, different interpretations");
        }
        Check(Vision.Decode(Brief.Shield,["broad","unknown","yes"]).Retry &&
              Vision.Decode(Brief.Wand,["broad","unknown","yes"]).Value==Grade.Partial,"Only request relevant detail");
        Check(Vision.Decode(Brief.Wand,["broad","filled","unknown"]).Retry &&
              Vision.Decode(Brief.Shield,["unclear","open","no"]).Retry,"No guess on missing evidence");
        Check(Vision.Decode(Brief.Wand,["slender","filled","invented"]).Value==null &&
              Vision.Decode(Brief.Red,["free-form text","strong","red"]).Value==null,"Untrusted inference");
        Check(Vision.Decode(Brief.Shield,["broad","open","yes"]).Icon=="sealopen" &&
              Festival.Sample(Brief.Shield,1).Icon=="ring","Shape evidence gets a charm, a picked bangle gets a model");
        Check(Vision.Decode(Brief.Green,["book","strong","green"]).Icon=="sealgreen" &&
              Festival.Sample(Brief.Green,2).Icon=="book","Colour evidence gets a charm, an inventory book gets a model");
        r=new Council(true);
        r.Join(r.Code);r.Join(r.Code);
        t=100000;
        for(int i=0;i<4;i++){
            r.Ready(1,i,t);r.Ready(0,i,t);
            var brief=r.View(0,t);
            Check(brief.turn==i+1 && brief.length==4 && brief.interpret==(i%2==1) &&
                  brief.prompt==new[]{"Red","Shield","Blue","Wand"}[i],"Shared season schedule");
            t=r.Start;
            if(i==1){
                r.Lock(1,2,a,t);
                r.Finish(1,2,a,t+300,Vision.Decode(Brief.Shield,["unclear","unknown","no"]));
                Check(r.View(1,t+300).notice!=null && r.View(0,t+300).notice==null &&
                      r.Deadline==t+30000,"Private Collector retry");
            }
            int index=new[]{0,1,1,0}[i];
            int before=r.Bank[0];
            r.Offer(1,i+1,b,t+6000,index);
            Check(!r.View(0,t+6000).players[1].shown && r.Bank[1]==before,"Hidden from host");
            r.Offer(0,i+1,a,t+6000,index);
            var first=r.View(1,r.Reveal+r.Beat-1);
            var second=r.View(0,r.Reveal+r.Beat);
            Check(first.players[0].offering.line.Length>0 && first.players[1].offering==null &&
                  second.players[1].offering.line!=null && second.players[1].bank==before,"Shared beat");
            t=r.Reveal+2*r.Beat;
            var last=r.View(0,t);
            Check(last.phase=="award" && last.final==(i==3) &&
                  last.players.All(p=>p.bank==before+(i==1?56:96)),"Tied ledger");
        }
        r.Ready(0,4,t);
        Check(r.Bank[0]==344 && r.View(1,t).final,"One vote preserves totals");
        r.Ready(1,4,t+1);
        Check(r.Number==5 && r.Request==Brief.Green && r.Bank.All(v=>v==0) &&
              !r.Lock(1,1,b,r.Start),"Fresh rematch rejects old round IDs");
        Console.WriteLine($"Passed {count} room checks.");
    }
}
