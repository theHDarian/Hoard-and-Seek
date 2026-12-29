using System;

namespace Hoard
{
    public sealed partial class ColourRound
    {
        public readonly bool Royal;
        public const int RoyalFirst=ShieldPrompt+GuestCount, RoyalKey=40, Favour=20;
        public int Commission=>Prompt-RoyalFirst;
        // Heart crown, star mug, fern book. The Crown's pointed outline fails round.
        int RoyalProp=>Commission switch {0=>3,1=>1,_=>2};
        public string RoyalQuestion=>Commission switch {
            0=>"What makes this worthy of our brow?",
            1=>"Why should this grace our banquet?",
            _=>"Which royal duty merits this wand?"
        };
        public int Winner {get;private set;}=-1;
        public string Decree {get;private set;}
        public bool Chosen=>Phase==Visit.Proclamation || Phase==Visit.Result;
        readonly int[] seals=new int[2], craft=new int[2], caseMade=new int[2];
        public int Seals(int seat)=>seals[seat];
        public int Craft(int seat)=>craft[seat];
        public int Case(int seat)=>caseMade[seat];
        public int Physical(int seat)=>Marks(Commission,seals[seat]);
        public static int Marks(int brief,int bits)
        {
            if((uint)brief>=3 || (uint)bits>7)throw new ArgumentOutOfRangeException();
            return ((bits&1)!=0?(brief==1?25:20):0)+((bits&2)!=0?(brief==1?15:20):0)+
                   ((bits&4)!=0?10:0);
        }
        void ResetCourt(int brief)
        {
            Prompt=RoyalFirst+brief;
            Winner=-1;Decree=null;Speaker=0;
            craft[0]=craft[1]=caseMade[0]=caseMade[1]=seals[0]=0;
            seals[1]=brief switch {0=>6,1=>7,_=>2};
            Friend=Score.Commission(FriendTime,Physical(1));
        }
        // The PC supplies three independent observations. Only the court assigns marks.
        public void Examine(int id,int flags,int charm,double now)
        {
            if(!Royal || Phase!=Visit.Inspect || Request!=id || Outcome!=ColourResult.None)return;
            bool valid=flags>=8 && flags<=15 && (uint)charm<=10;
            var grade=!valid?(flags==4?ColourResult.Unclear:ColourResult.Error):
                flags==15?ColourResult.Strong:flags==8?ColourResult.Miss:ColourResult.Partial;
            Observe(id,grade,null,now);
            if(!Submitted)return;
            seals[0]=flags&7;
            Charm=charm;
            Mine=Score.Commission(Shot-Began,Physical(0));
        }
        static int Band(int level)=>level==2?15:level==1?5:0;
        void SealPitch(int idea,int logic)
        {
            craft[Speaker]=Band(Math.Min(idea,logic));
            caseMade[Speaker]=Band(logic);
            int match=Physical(Speaker)+craft[Speaker]+caseMade[Speaker];
            if(Speaker==0)Mine=Score.Commission(Shot-Began,match);
            else Friend=Score.Commission(FriendTime,match);
        }
        public static int SelectFavourite(int a,int b,double first,double second,int round)
        {
            if(a!=b)return a>b?0:1;
            if(first!=second)return first<second?0:1;
            return round&1; // Rotate precedence on an exact clock tie.
        }
        void CourtTick(double now,double t)
        {
            switch(Phase)
            {
                case Visit.Podium when t>=2.6:
                    Ask(Submitted?0:1,now);
                    break;
                case Visit.Reward when t>=8.5:
                    if(Speaker==0){Ask(1,now);break;}
                    Winner=Submitted?SelectFavourite(Mine.Match,Friend.Match,Shot-Began,FriendTime,Number):1;
                    Words=null;Emote=0;
                    Enter(Visit.Deliberation,now);
                    break;
                case Visit.Deliberation when t>=4.5 && (Decree!=null || t>=7):
                    Decree??=Commission switch {
                        0=>"Our illustrious brow shall suffer this crown.",
                        1=>"This vessel may approach the imperial table.",
                        _=>"We entrust our most trivial miracles to this wand."
                    };
                    if(Winner==0)Bonus=Favour;else OtherBonus=Favour;
                    Enter(Visit.Proclamation,now);
                    break;
                case Visit.Proclamation when t>=7:
                    Finish(now);
                    break;
            }
        }
    }
}
