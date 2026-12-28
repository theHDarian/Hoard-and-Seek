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
        public const int RoundPrompt=4, RectanglePrompt=5, PairStart=6, PromptCount=14, SelectFirst=10;
        public int Prompt { get; private set; }
        // The panel lists each colour with round, then rectangular.
        public bool Paired => Prompt>=PairStart;
        public int ColourIndex => Paired?(Prompt-PairStart)/2:Prompt;
        public int ShapeIndex => Paired?RoundPrompt+(Prompt-PairStart)%2:Prompt;
        // Juniper tries a book for red + rectangular. It gets the shape alone.
        public int PropIndex => Prompt==RoundPrompt?0:Prompt==RectanglePrompt || Prompt==PairStart+1?2:ColourIndex;
        public Grade MyColour { get; private set; }
        public Grade MyShape { get; private set; }
        public Grade FriendColour => PropIndex==ColourIndex?Grade.Strong:Grade.Absent;
        public Grade FriendShape => ShapeIndex==RoundPrompt?
            (PropIndex==0?Grade.Partial:Grade.Absent):
            (PropIndex==2?Grade.Strong:PropIndex==1?Grade.Partial:Grade.Absent);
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
        public const double ExitTime=1.57, ShowTime=5.7;
        public double VerdictTime => Paired?5.5:4.2;
        public double BriefLength => Prompt==0 || Prompt>=RoundPrompt?6.1:4.85;
        public double FriendTime => 9+PropIndex*2;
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
            int selection=key-SelectFirst;
            bool chosen=(uint)selection<PromptCount;
            if(key!=1 && !(chosen && (Phase==Visit.Gather || Phase==Visit.Result)))return;
            switch(Phase)
            {
                case Visit.Result:
                    Number++;
                    goto case Visit.Gather;
                case Visit.Gather:
                    Prompt=chosen?selection:Phase==Visit.Result?(Prompt+1)%PromptCount:0;
                    MyColour=MyShape=Grade.Absent;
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
        static bool IsGrade(ColourResult value)=>value==ColourResult.Strong ||
            value==ColourResult.Partial || value==ColourResult.Miss;
        public void Observe(int id,ColourResult answer,string observed,double now,ColourResult shape=ColourResult.None)
        {
            if(Phase!=Visit.Inspect || Request!=id || Outcome!=ColourResult.None)return;
            // A pair is one submission. Never seal half of a response.
            if(now-Entered>=12 || (Paired && IsGrade(answer)?!IsGrade(shape):shape!=ColourResult.None))
                answer=ColourResult.Error;
            if(answer==ColourResult.Unclear)
            {
                if(now<=Began+Round.Limit)Enter(Visit.Frame,now,Prompt>=RoundPrompt?
                    "Show the whole outline":"Move closer and try again");
                else {Outcome=ColourResult.Unclear;Enter(Visit.Wait,now);}
                return;
            }
            if(!IsGrade(answer))answer=ColourResult.Error;
            else if(Paired)
            {
                MyColour=(Grade)((int)answer-1);
                MyShape=(Grade)((int)shape-1);
                answer=answer==shape?answer:ColourResult.Partial;
            }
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
                    if(Submitted)Mine=Paired?new Score(Shot-Began,MyColour,MyShape):
                        new Score(Shot-Began,(Grade)((int)Outcome-1));
                    Friend=Paired?new Score(FriendTime,FriendColour,FriendShape):
                        new Score(FriendTime,Prompt==RoundPrompt?Grade.Partial:Grade.Strong);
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
