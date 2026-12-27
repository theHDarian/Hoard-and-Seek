using System;

namespace Hoard
{
    // The PC supplies observations, never points or the time of a find.
    public enum Visit : byte { Gather, Brief, Depart, Hunt, Frame, Review, Inspect, Wait, Reunion, Podium, Result }
    public enum ColourResult : byte { None, Miss, Partial, Strong, Unclear, Error, Pass, Timeout }

    public sealed class ColourRound
    {
        public Visit Phase { get; private set; }
        public int Number { get; private set; }
        public int Colour => Number%4;
        public double Entered { get; private set; }
        public double Began { get; private set; }
        public double Shot { get; private set; }
        public int Request { get; private set; }
        public string Notice { get; private set; }
        public string Seen { get; private set; }
        public ColourResult Outcome { get; private set; }
        public Score Mine { get; private set; }
        public Score Friend { get; private set; }
        public int Bank { get; private set; }
        public int OtherBank { get; private set; }
        public const double ExitTime=1.57, ShowTime=5.7, VerdictTime=4.2;
        public double BriefLength => Colour==0?6.1:4.85;
        public double FriendTime => 9+Colour*2;
        public bool Submitted => Outcome==ColourResult.Strong || Outcome==ColourResult.Partial || Outcome==ColourResult.Miss;
        public double Left(double now)=>Math.Max(0,Round.Limit-(now-Began));
        public bool Searching => Phase==Visit.Hunt || Phase==Visit.Frame || Phase==Visit.Review;
        public bool FriendReady(double now)=>now>=Began+FriendTime;

        void Enter(Visit next,double now,string note=null)
        {
            Phase=next; Entered=now; Notice=note;
        }
        public void Act(int key,double now,byte[] rgb,double frameTime)
        {
            if(Searching && now>Began+Round.Limit){Tick(now);return;}
            if(key==3 && Searching)
            {
                Outcome=ColourResult.Pass;
                Enter(Visit.Wait,now);
                return;
            }
            if(key==2)
            {
                if(Phase==Visit.Frame)Enter(Visit.Hunt,now);
                else if(Phase==Visit.Review)Enter(Visit.Frame,now);
                return;
            }
            if(key!=1)return;
            switch(Phase)
            {
                case Visit.Result:
                    Number++;
                    goto case Visit.Gather;
                case Visit.Gather:
                    Mine=Friend=default; Outcome=ColourResult.None; Seen=null; Shot=0;
                    Enter(Visit.Brief,now);
                    break;
                case Visit.Hunt:
                    Enter(Visit.Frame,now);
                    break;
                case Visit.Frame:
                    if(frameTime<Entered || frameTime>now || now-frameTime>Round.Fresh)
                    {Notice="Waiting for the Eye";return;}
                    Notice=Pigment.Quality(rgb);
                    if(Notice!=null)return;
                    Shot=now;
                    Enter(Visit.Review,now);
                    break;
                case Visit.Review:
                    Request++;
                    Enter(Visit.Inspect,now);
                    break;
            }
        }
        public void Observe(int id,ColourResult answer,string observed,double now)
        {
            if(Phase!=Visit.Inspect || Request!=id || Outcome!=ColourResult.None)return;
            if(now-Entered>=12)answer=ColourResult.Error;
            if(answer==ColourResult.Unclear)
            {
                if(now<=Began+Round.Limit)Enter(Visit.Frame,now,"Move closer and try again");
                else {Outcome=ColourResult.Unclear;Enter(Visit.Wait,now);}
                return;
            }
            if(answer!=ColourResult.Strong && answer!=ColourResult.Partial && answer!=ColourResult.Miss)
                answer=ColourResult.Error;
            Outcome=answer;
            Seen=observed;
        }
        public void Tick(double now)
        {
            double t=now-Entered;
            if(Searching && now>Began+Round.Limit)
            {
                Outcome=ColourResult.Timeout;
                Enter(Visit.Wait,now);
                return;
            }
            switch(Phase)
            {
                case Visit.Brief when t>=BriefLength: Enter(Visit.Depart,now);break;
                case Visit.Depart when t>=ExitTime: Began=now;Enter(Visit.Hunt,now);break;
                case Visit.Inspect:
                    if(t>=12 && Outcome==ColourResult.None)Outcome=ColourResult.Error;
                    if(t>=2.5 && Outcome!=ColourResult.None)Enter(Visit.Wait,now);
                    break;
                case Visit.Wait when t>=2.35 && FriendReady(now):
                    // The scripted friend found a matching item. Resolve both seats together.
                    if(Submitted)Mine=new Score(Shot-Began,(Grade)((int)Outcome-1));
                    Friend=new Score(FriendTime,Grade.Strong);
                    Enter(Visit.Reunion,now);
                    break;
                case Visit.Reunion when t>=ShowTime: Enter(Visit.Podium,now);break;
                case Visit.Podium when t>=2*VerdictTime+.85:
                    Bank+=Mine.Gold; OtherBank+=Friend.Gold;
                    Enter(Visit.Result,now);
                    break;
            }
        }
    }
}
