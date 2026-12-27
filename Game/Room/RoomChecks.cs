#nullable enable
using Hoard;
using System.Text.Json;

static class RoomChecks
{
    public static void Run()
    {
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
        r.Finish(0,1,a,t+20000,"apple",Grade.Strong,"red");
        Check(r.Reveal<0 && r.Bank.All(total=>total==0),"Private inspection never awards early");
        Check(!JsonSerializer.Serialize(r.View(1,t+21000)).Contains("apple"),"Hidden");
        Check(r.Lock(1,1,b,r.Deadline),"Inclusive deadline");
        r.Finish(1,1,b,r.Deadline+5000,"jar",Grade.Partial,"blue");
        Check(r.Bank.SequenceEqual(new[]{92,40}),"Delay independent");
        var reveal=JsonSerializer.Serialize(r.View(0,r.Reveal));
        Check(reveal.Contains("apple") && !reveal.Contains("jar") && !reveal.Contains("40,"),"Reveal one at a time");
        r.Finish(1,1,b,r.Reveal+1,"jar",Grade.Strong,"blue");
        Check(r.Bank[1]==40,"One award");
        t=r.Reveal+5000;
        r.Ready(0,1,t);r.Ready(1,1,t);
        Check(!r.Lock(0,1,a,r.Start),"Stale round");
        Check(r.Lock(0,2,a,r.Start),"New round");
        r.Finish(0,2,a,r.Start+1,"",null,"",true);
        Check(!r.Lock(0,2,a,r.Start+2) && r.Lock(0,2,b,r.Start+3),"Retry uses fresh ID");
        r.Finish(0,2,b,r.Start+4,"cup",Grade.Strong,"blue");
        Check(!r.Lock(1,2,b,r.Deadline+1) && r.Bank[0]==192,"Late or disconnected friend");
        t=r.Reveal+5000;
        r.Ready(0,2,t);r.Ready(1,2,t);
        r.Lock(0,3,a,r.Start,true);r.Lock(1,3,b,r.Start);
        r.Finish(1,3,b,r.Start+Council.JudgeWait,"toy",Grade.Strong,"green");
        Check(JsonSerializer.Serialize(r.View(1,r.Reveal+5000)).Contains("Judge unavailable") &&
              r.Bank.SequenceEqual(new[]{192,40}),"Timeout and pass");
        Console.WriteLine($"Passed {count} room checks.");
    }
}
