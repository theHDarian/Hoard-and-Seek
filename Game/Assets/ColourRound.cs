using System;

namespace Hoard
{
    // The PC supplies observations, never points or the time of a find.
    public enum Visit : byte { Gather, Brief, Depart, Hunt, Frame, Review, Inspect, Wait, Reunion, Podium, Result, Question, Pitch, Reward, Deliberation, Proclamation }
    public enum ColourResult : byte { None, Miss, Partial, Strong, Unclear, Error, Pass, Timeout }

    public enum ShieldUse : byte { Unknown, Cover, Catch, Parry }

    public sealed partial class ColourRound
    {
        public Visit Phase { get; private set; }
        public int Number { get; private set; }
        public const int RoundPrompt=4, RectanglePrompt=5, PairStart=6, PromptCount=14, SelectFirst=10;
        public const int ShieldPrompt=PromptCount;
        public readonly bool Knight;
        public ShieldUse Use { get; private set; }
        public readonly bool Defence;
        public const int FirstGuest=30, GuestCount=6;
        public readonly bool Stories;
        public int Guest=>Knight && !Royal?Prompt-ShieldPrompt:0;
        public int Charm {get;private set;}
        readonly Random chance=new Random();
        int lastHearing=-2;
        public ColourRound(bool knight=false,bool defence=false,bool stories=false,bool royal=false)
        {
            Royal=royal;
            Stories=stories && !Royal;
            Knight=knight || Stories || Royal;
            Defence=Royal || Stories || knight && defence;
            Prompt=Royal?RoyalFirst:Knight?ShieldPrompt:0;
        }
        public int Prompt { get; private set; }
        // The panel lists each colour with round, then rectangular.
        public bool Paired => !Knight && Prompt>=PairStart;
        public int ColourIndex => Paired?(Prompt-PairStart)/2:Prompt;
        public int ShapeIndex => Paired?RoundPrompt+(Prompt-PairStart)%2:Prompt;
        // Juniper tries a book for red + rectangular. It gets the shape alone.
        // Vary the rival's choice on repeats and on successive six-hunt tours.
        bool OddFind=>(Number+Number/GuestCount)%2!=0;
        public int PropIndex => Royal?RoyalProp:Guest switch {
            1=>OddFind?2:3, 2 or 5=>OddFind?2:1, 3=>OddFind?2:3, 4=>OddFind?1:2,
            _=>ClassicProp
        };
        public Grade RivalGrade=>Guest switch {
            1=>Grade.Partial, 2 or 3 or 4 or 5=>OddFind?Grade.Partial:Grade.Strong,
            _=>Prompt==RoundPrompt?Grade.Partial:Grade.Strong
        };
        int ClassicProp => Knight?(Number+2)%3:Prompt==RoundPrompt?0:Prompt==RectanglePrompt || Prompt==PairStart+1?2:ColourIndex;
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
        public double VerdictTime => Knight?6.5:Paired?5.5:4.2;
        public double BriefLength => Knight?9.55:Prompt==0 || Prompt>=RoundPrompt?6.1:4.85;
        public double FriendTime => 9+PropIndex*2;
        public bool Submitted => Outcome==ColourResult.Strong || Outcome==ColourResult.Partial || Outcome==ColourResult.Miss;
        public double Limit=>Royal?45:Round.Limit;
        public double Left(double now)=>Math.Max(0,Limit-(now-Began));
        public bool Searching => Phase==Visit.Hunt || Phase==Visit.Frame || Phase==Visit.Review;
        public bool FriendReady(double now)=>now>=Began+FriendTime;

        // Both ordinary verdicts stand. Only the hearing adds to them.
        public bool Hearing=>Phase==Visit.Question || Phase==Visit.Pitch || Phase==Visit.Reward;
        public int Speaker {get;private set;}
        public string Words {get;private set;}
        string reply;
        int pending;
        public int Bonus {get;private set;}
        public int OtherBonus {get;private set;}
        public int Payout=>Speaker==0?Bonus:OtherBonus;
        public int Emote {get;private set;}
        public double EmoteTime {get;private set;}
        public int Lead=>Bank+Mine.Gold+Bonus-OtherBank-Friend.Gold-OtherBonus;
        public int Gain=>Speaker==0?Lead:-Lead;
        public bool Overtook=>Payout>0 && Gain>0 && Gain<=Payout;
        public double ReadingTime=>Words!=null && Words.Length>55?6:3.7;

        void Ask(int seat,double now)
        {
            Speaker=seat; Words=reply=null; pending=Emote=0;
            Enter(Visit.Question,now);
        }
        public void Dialogue(int number,int seat,Visit expected,string text,int idea,int logic,double now)
        {
            if(Royal && Phase==Visit.Deliberation && expected==Phase && seat==Winner &&
               (Number&65535)==number && Decree==null && !string.IsNullOrWhiteSpace(text) &&
               text.Length<=72 && !text.Contains("<") && idea==0 && logic==0)
            {Decree=text;return;}
            if(!Hearing || expected!=Phase || (Number&65535)!=number || Speaker!=seat ||
                string.IsNullOrWhiteSpace(text) || text.Length>96 || text.Contains("<") ||
                (uint)idea>2 || (uint)logic>2)return;
            if(Phase==Visit.Question && Words==null)Words=text;
            else if(Phase==Visit.Pitch && reply==null)
            {
                reply=text;
                if(Royal)SealPitch(idea,logic);
                else pending=5*(idea+logic);
            }
        }
        public void Present(int number,int seat,string text,double now)
        {
            if(Phase!=Visit.Question || Words==null || (Number&65535)!=number || Speaker!=seat ||
               string.IsNullOrWhiteSpace(text) || text.Length>96 || text.Contains("<"))return;
            Words=text;
            Enter(Visit.Pitch,now);
        }
        void Reward(double now)
        {
            if(Royal)
            {
                Words=reply??"Silence earns no distinction.";
                Enter(Visit.Reward,now);
                return;
            }
            if(Speaker==0)Bonus=pending;else OtherBonus=pending;
            Words=reply??"We shall keep the original award.";
            Enter(Visit.Reward,now);
        }
        void Finish(double now)
        {
            Bank+=Mine.Gold+Bonus; OtherBank+=Friend.Gold+OtherBonus;
            Words=reply=null; Emote=0;
            Enter(Visit.Result,now);
        }

        void Enter(Visit next,double now,string note=null)
        {
            Phase=next; Entered=now; Notice=note;
        }
        public void Act(int key,double now,byte[] rgb,double frameTime)
        {
            if(Hearing)
            {
                if(key>=5 && key<=8){Emote=key;EmoteTime=now;}
                if(Phase==Visit.Question && Speaker==0 && key==3)
                {
                    reply=Royal?"We shall judge the object alone.":"As you wish. Your award stands.";
                    Reward(now);
                }
                return;
            }
            if(Searching && now>Began+Limit){Tick(now);return;}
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
            bool commission=Royal && (uint)(key-RoyalKey)<3;
            bool chosen=!Knight && (uint)selection<PromptCount;
            bool picked=Stories && (uint)(key-FirstGuest)<GuestCount;
            if(key!=1 && !((chosen || picked || commission) && (Phase==Visit.Gather || Phase==Visit.Result)))return;
            switch(Phase)
            {
                case Visit.Result:
                    Number++;
                    goto case Visit.Gather;
                case Visit.Gather:
                    Bonus=OtherBonus=0;
                    Mine=Friend=default;
                    Use=ShieldUse.Unknown;
                    Charm=0;
                    if(Royal)ResetCourt(commission?key-RoyalKey:Phase==Visit.Result?(Commission+1)%3:0);
                    else Prompt=Stories?ShieldPrompt+(picked?key-FirstGuest:(Guest+1)%GuestCount):
                        Knight?ShieldPrompt:chosen?selection:Phase==Visit.Result?(Prompt+1)%PromptCount:0;
                    MyColour=MyShape=Grade.Absent;
                    Outcome=ColourResult.None; Seen=null; Shot=0;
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
        // The shield observer supplies a use, never a score. Unknown wire
        // values are a broken response, distinct from an unclear picture.
        public void ObserveShield(int id,ShieldUse use,double now)
        {
            if(!Knight || Phase!=Visit.Inspect || Request!=id || Outcome!=ColourResult.None)return;
            var grade=use switch {
                ShieldUse.Cover=>ColourResult.Strong,
                ShieldUse.Catch or ShieldUse.Parry=>ColourResult.Partial,
                ShieldUse.Unknown=>ColourResult.Unclear,
                _=>ColourResult.Error
            };
            Observe(id,grade,null,now);
            if(Submitted)Use=use;
        }
        public void Interpret(int id,ColourResult grade,int charm,string reason,double now)
        {
            if(!Stories || Phase!=Visit.Inspect || Request!=id || Outcome!=ColourResult.None)return;
            if(IsGrade(grade) && ((uint)charm>10 || string.IsNullOrWhiteSpace(reason) ||
                reason.Length>60 || reason.Contains("<")))grade=ColourResult.Error;
            Observe(id,grade,reason,now);
            if(Submitted)Charm=charm;
        }
        public void Observe(int id,ColourResult answer,string observed,double now,ColourResult shape=ColourResult.None)
        {
            if(Phase!=Visit.Inspect || Request!=id || Outcome!=ColourResult.None)return;
            // A pair is one submission. Never seal half of a response.
            if(now-Entered>=12 || (Paired && IsGrade(answer)?!IsGrade(shape):shape!=ColourResult.None))
                answer=ColourResult.Error;
            if(answer==ColourResult.Unclear)
            {
                if(now<=Began+Limit)Enter(Visit.Frame,now,Knight?"Show me your find again":Prompt>=RoundPrompt?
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
        // One roll for the table, after both reveals. Speed and bonus gold never count.
        public static int Odds(int belowFull,int valid)
        {
            if(valid<=0 || belowFull<0 || belowFull>valid)return 0;
            if(belowFull==0)return 15;
            if(belowFull==valid)return 80;
            return 2*belowFull<valid?25:2*belowFull==valid?40:60;
        }
        public int DefenceChance=>!Defence || !Submitted?0:!Stories?100:
            lastHearing==Number-1?0:Odds((Mine.Match<80?1:0)+(Friend.Match<80?1:0),2);

        public void Tick(double now,int? draw=null)
        {
            double t=now-Entered;
            if(Searching && now>Began+Limit)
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
                    if(Royal){Enter(Visit.Reunion,now);break;}
                    if(Submitted)Mine=Paired?new Score(Shot-Began,MyColour,MyShape):
                        new Score(Shot-Began,(Grade)((int)Outcome-1));
                    Friend=Paired?new Score(FriendTime,FriendColour,FriendShape):
                        new Score(FriendTime,RivalGrade);
                    Enter(Visit.Reunion,now);
                    break;
                case Visit.Reunion when t>=ShowTime: Enter(Visit.Podium,now);break;
                case Visit.Podium when Royal:
                case Visit.Deliberation:
                case Visit.Proclamation:
                    CourtTick(now,t);
                    break;
                case Visit.Podium when t>=2*VerdictTime+.85:
                    if(DefenceChance>(draw??chance.Next(100)))
                    {
                        lastHearing=Number;
                        Ask(0,now);
                    }
                    else Finish(now);
                    break;
                case Visit.Question:
                    if(Words==null && t>=6)Words=Royal?RoyalQuestion:Guest==0?"How would this protect Sir Pip?":"How would our guest use this find?";
                    if(t>=(Speaker==0?90:16))Reward(now);
                    break;
                case Visit.Pitch:
                    if(t>=ReadingTime && (reply!=null || t>=15))Reward(now);
                    break;
                case Visit.Reward when Royal:
                    CourtTick(now,t);
                    break;
                case Visit.Reward when t>=4.8:
                    if(Speaker==0)Ask(1,now);else Finish(now);
                    break;
            }
        }
    }
}
