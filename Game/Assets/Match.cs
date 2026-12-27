using System;
using System.Collections.Generic;

namespace Hoard
{
    // The room serializes calls to this ledger. Local practice drives the same
    // ledger on the scene thread. All times are monotonic milliseconds.
    public class Match
    {
        public const int Duration=(int)Round.Limit*1000, JudgeWait=12000;
        public readonly string Code;
        public readonly int[] Bank=new int[2];
        public readonly bool[] Joined=new bool[2];
        readonly bool[] ready=new bool[2];
        readonly HashSet<Guid>[] seen={new HashSet<Guid>(),new HashSet<Guid>()};
        readonly Entry[] entries=new Entry[2];
        readonly Score[] awards=new Score[2];
        readonly string[] notices=new string[2];
        public int Number {get;private set;}
        public long Start {get;private set;}
        public long Reveal {get;private set;}=-1;
        public readonly bool Mixed;
        public Match(string code,bool mixed){Code=code;Mixed=mixed;}
        public Brief Request=>Festival.Request(Number,Mixed);
        public long Deadline=>Start+Duration;
        public int Beat=>Mixed?Festival.Beat:2400;
        public bool Final=>Mixed && Number>0 && Number%Festival.Length==0;
        public string Phase(long now)=>Number==0?"lobby":Reveal>=0?
            (now<Reveal+2*Beat?"reveal":"award"):
            now<Start?"brief":now<=Deadline?"hunt":"judging";

        sealed class Entry
        {
            public Guid Id;
            public long At;
            public Finding Finding;
            public string Status;
        }
        static Entry Skip(string why)=>new Entry{Status=why};

        public void Ready(int seat,int round,long now)
        {
            Advance(now);
            if(Number!=round || (Number!=0 && Phase(now)!="award"))return;
            ready[seat]=true;
            if(!ready[0] || !ready[1])return;
            // Keep round IDs monotonic across rematches. Late offers cannot
            // be mistaken for offers in a new match with the same prompt.
            if(Final)Array.Clear(Bank,0,2);
            Number++;
            Start=now+3000;
            Reveal=-1;
            Array.Clear(ready,0,2);
            Array.Clear(entries,0,2);
            Array.Clear(awards,0,2);
            Array.Clear(notices,0,2);
            foreach(var ids in seen)ids.Clear();
        }

        public bool Lock(int seat,int round,Guid id,long now,bool pass=false)
        {
            Advance(now);
            if(round!=Number || Phase(now)!="hunt" || entries[seat]!=null ||
               id==Guid.Empty || !seen[seat].Add(id))return false;
            notices[seat]=null;
            entries[seat]=pass?Skip("Passed"):new Entry{Id=id,At=now-Start,Status="Pending"};
            Advance(now);
            return true;
        }
        public void Offer(int seat,int round,Guid id,long now,int item)
        {
            var result=Festival.Sample(Request,item);
            if(Lock(seat,round,id,now)) Finish(seat,round,id,now,result);
        }
        public void Finish(int seat,int round,Guid id,long now,Finding f)
        {
            Advance(now);
            var entry=entries[seat];
            if(Number!=round || entry==null || entry.Status!="Pending" || entry.Id!=id)return;
            if(f.Retry && now<=Deadline)
            {
                entries[seat]=null;
                notices[seat]=Request>=Brief.Shield?"Show me the whole outline. Try another angle.":
                    "No clear view. Try another angle or pass.";
            }
            else if(!f.Retry && f.Value is Grade g && (uint)g<=2 && !string.IsNullOrWhiteSpace(f.Label) && f.Label.Length<=32)
            {
                entry.Finding=f;
                entry.Status=g.ToString();
            }
            else entries[seat]=Skip(f.Retry?"Unclear":"Judge unavailable");
            Advance(now);
        }
        public void Advance(long now)
        {
            if(Number==0 || Reveal>=0)return;
            bool pending=false;
            for(int i=0;i<2;i++)
            {
                if(entries[i]==null && now>Deadline)entries[i]=Skip("Time up");
                if(entries[i]?.Status=="Pending" && now>=Start+entries[i].At+JudgeWait)
                    entries[i]=Skip("Judge unavailable");
                if(entries[i]==null || entries[i].Status=="Pending")pending=true;
            }
            if(pending)return;
            Reveal=now;
            for(int i=0;i<2;i++)
            {
                if(entries[i].Finding.Value is Grade g)awards[i]=new Score(entries[i].At/1000d,g);
                Bank[i]+=awards[i].Gold;
            }
        }
        Offering Unwrap(int i)
        {
            var entry=entries[i];
            var f=entry.Finding;
            var score=awards[i];
            string line=f.Value.HasValue?Festival.Remark(Request,f,i):
                entry.Status=="Passed"?"A wise dragon knows when to rest.":
                entry.Status=="Time up"?"There goes the bell! Perhaps next time.":
                entry.Status=="Unclear"?"I couldn't quite see it in time.":"The lens needs a repair. No verdict this time.";
            return new Offering{label=f.Label??"",status=entry.Status,colour=f.Colour??"",
                icon=f.Icon??"",line=line,match=score.Match,speed=score.Speed,gold=score.Gold};
        }
        public Snapshot View(int seat,long now)
        {
            Advance(now);
            string phase=Phase(now);
            var players=new SeatView[2];
            for(int i=0;i<2;i++)
            {
                var item=entries[i];
                bool show=Reveal>=0 && now>=Reveal+Beat*i;
                players[i]=new SeatView{
                    joined=Joined[i], ready=ready[i], locked=item!=null, shown=show,
                    pending=i==seat && item?.Status=="Pending",
                    bank=Bank[i]-(Reveal>=0 && phase!="award"?awards[i].Gold:0),
                    offering=show?Unwrap(i):null
                };
            }
            return new Snapshot{code=Code,seat=seat,round=Number,phase=phase,players=players,
                notice=notices[seat],turn=Mixed && Number>0?1+(Number-1)%Festival.Length:Number,
                length=Mixed?Festival.Length:0,final=Final,beat=Beat,
                elapsed=Reveal<0?0:(int)Math.Min(2*Beat,now-Reveal),
                prompt=Number==0?"":Request.ToString(),interpret=Request>=Brief.Shield,
                title=Festival.Title(Request),criteria=Festival.Criteria(Request),
                next=Festival.Title(Festival.Request(Number+1,Mixed)),
                left=(int)(phase=="brief"?Start-now:phase=="hunt"?Deadline-now:0)};
        }
    }
}
