using System;

namespace Hoard
{
    public enum Stage { Ready, Hunt, Review, Inspect, Award }
    public enum Tone { Red, Blue, Green, Yellow, Other }
    public enum Grade { Absent, Partial, Strong }

    public readonly struct Score
    {
        public readonly int Match, Speed;
        public int Gold => Match + Speed;
        public static byte Attribute(Grade grade) => (byte)(20 * (int)grade);
        internal static Score Commission(double seconds,int match)
        {
            if(!(seconds>=0 && seconds<=45) || (uint)match>80)throw new ArgumentOutOfRangeException();
            int speed=match==0?0:(int)Math.Round(20*(1-seconds/45),MidpointRounding.AwayFromZero);
            return new Score(match,speed);
        }
        Score(int match,int speed){Match=match;Speed=speed;}
        public Score(double seconds, params Grade[] grades)
        {
            if (seconds < 0 || seconds > Round.Limit || double.IsNaN(seconds) || grades.Length == 0)
                throw new ArgumentOutOfRangeException();
            double sum = 0;
            foreach (var g in grades)
            {
                if ((uint)g > 2) throw new ArgumentException("Invalid grade");
                sum += (int)g;
            }
            double match = 40 * sum / grades.Length;
            double bonus = match == 0 ? 0 : 20 * (1 - seconds / Round.Limit);
            Match = (int)Math.Round(match, MidpointRounding.AwayFromZero);
            Speed = (int)Math.Round(match + bonus, MidpointRounding.AwayFromZero) - Match;
        }
    }

    // Fixed training swatches for a three-neighbour colour classifier.
    // Normalize out exposure, retaining a separate low-chroma rejection band.
    public static class Pigment
    {
        static readonly int[][] Palette = {
            new[]{0xe32822,0xb6233e,0x8f0f13,0xe83a52,0xfe573b,0xcc1022},
            new[]{0x205cca,0x368fe2,0x147eaf,0x3c49b8,0x52a5db,0x151e68},
            new[]{0x148e41,0x4ca51c,0x05693a,0x62be59,0x2ca278,0x88ca38},
            new[]{0xffdf18,0xf4d34a,0xd7cf25,0xf9eb5c,0xdbc000,0xffc91b},
            new[]{0xfe8d24,0xea7536,0xc78162,0xcd9b81,0xe59376,0xaa653d,
                  0xf7b590,0xc39e87,0x7e4bb3,0xad3adb,0xf632b0,0xc53fa3,0x21babf,0x14d5d2}
        };
        struct Point
        {
            public float r,g,b;
            public Tone label;
            public Point(int r,int g,int b,Tone label)
            {
                float sum = r+g+b;
                this.r=r/sum; this.g=g/sum; this.b=b/sum;
                this.label=label;
            }
        }
        static readonly Point[] train = Train();
        static Point[] Train()
        {
            var points = new System.Collections.Generic.List<Point>();
            for(int i=0;i<Palette.Length;i++)
                foreach(int c in Palette[i])
                    points.Add(new Point(c>>16,(c>>8)&255,c&255,(Tone)i));
            return points.ToArray();
        }
        public static Tone Classify(int r,int g,int b)
        {
            int high=Math.Max(r,Math.Max(g,b)), low=Math.Min(r,Math.Min(g,b));
            if (high<36 || high-low<high*.28f) return Tone.Other;
            var p=new Point(r,g,b,Tone.Other);
            float a=10,best2=10,best3=10;
            Tone x=Tone.Other,y=x,z=x;
            foreach(var s in train)
            {
                float dr=p.r-s.r,dg=p.g-s.g,db=p.b-s.b;
                float d=dr*dr+dg*dg+db*db;
                if(d<a){best3=best2;z=y;best2=a;y=x;a=d;x=s.label;}
                else if(d<best2){best3=best2;z=y;best2=d;y=s.label;}
                else if(d<best3){best3=d;z=s.label;}
            }
            return y==z ? y : x;
        }
        public const int Side=384, Bytes=Side*Side*3;
        public static string Quality(byte[] rgb)
        {
            if(rgb==null || rgb.Length!=Bytes) return "No clear frame. Try again.";
            int dark=0, white=0, n=0;
            for(int y=4;y<Side;y+=8) for(int x=4;x<Side;x+=8)
            {
                int i=(y*Side+x)*3;
                if(Math.Max(rgb[i],Math.Max(rgb[i+1],rgb[i+2]))<35) dark++;
                if(Math.Min(rgb[i],Math.Min(rgb[i+1],rgb[i+2]))>244) white++;
                n++;
            }
            if(dark>n*.84) return "Too dark. Try more light.";
            if(white>n*.88) return "Too bright. Avoid glare.";
            return null;
        }
        public static int Coverage(byte[] rgb,Tone target)
        {
            // Same square as the preview. Give the central half more weight.
            int hits=0, total=0;
            for(int y=2;y<Side;y+=4) for(int x=2;x<Side;x+=4)
            {
                int i=(y*Side+x)*3;
                int w=x>=96 && x<288 && y>=96 && y<288 ? 3 : 1;
                total+=w;
                if(Classify(rgb[i],rgb[i+1],rgb[i+2])==target) hits+=w;
            }
            return (100*hits+total/2)/total;
        }
        public static Grade Rate(int percent) => percent>=42 ? Grade.Strong :
                                                  percent>=12 ? Grade.Partial : Grade.Absent;
    }

    public sealed class Round
    {
        public const double Limit=30, Fresh=.6, ReviewSeconds=15;
        public Stage Phase {get;private set;}
        public int Number {get;private set;}
        public Tone Target => (Tone)(Math.Max(0,Number-1)%4);
        public int Bank {get;private set;}
        public int Percent {get;private set;}
        public Score Points {get;private set;}
        public string Notice {get;private set;}
        public string PassReason {get;private set;}
        public byte[] Still {get;private set;}
        public double Began {get;private set;}
        public double Shot {get;private set;}
        public double Changed {get;private set;}
        public double Remaining(double now) => Math.Max(0,Limit-((Phase==Stage.Hunt?now:Shot)-Began));
        void Enter(Stage phase,double now){Phase=phase; Changed=now; Notice=null;}
        public void Start(double now)
        {
            if(Phase!=Stage.Ready && Phase!=Stage.Award) return;
            Number++; Began=now; Points=default; PassReason=null; Percent=0;
            Enter(Stage.Hunt,now);
        }
        public bool Capture(byte[] crop,double frameTime,double now)
        {
            if(Phase!=Stage.Hunt) return false;
            if(now>Began+Limit){Pass("Time is up",now);return false;}
            if(frameTime<Began || frameTime>now || now-frameTime>Fresh)
            { Notice="Waiting for a fresh frame."; return false; }
            Notice=Pigment.Quality(crop);
            if(Notice!=null) return false;
            Shot=now;
            Still=(byte[])crop.Clone();
            Enter(Stage.Review,now);
            return true;
        }
        public void Retake(double now)
        {
            if(Phase!=Stage.Review) return;
            Clear();
            Enter(Stage.Hunt,now);
            Tick(now);
        }
        public void Confirm(double now)
        {
            if(Phase!=Stage.Review) return;
            if(now-Changed>=ReviewSeconds){Retake(now);return;}
            Enter(Stage.Inspect,now);
            Percent=Pigment.Coverage(Still,Target);
            Points=new Score(Shot-Began,Pigment.Rate(Percent));
            Clear();
        }
        public void Pass(string reason,double now)
        {
            if(Phase!=Stage.Hunt && Phase!=Stage.Review) return;
            Clear(); PassReason=reason;
            Enter(Stage.Award,now);
        }
        void Clear(){if(Still!=null) Array.Clear(Still,0,Still.Length); Still=null;}
        public void Tick(double now)
        {
            if(Phase==Stage.Hunt && now>Began+Limit) Pass("Time is up",now);
            else if(Phase==Stage.Review && now-Changed>=ReviewSeconds) Retake(now);
            else if(Phase==Stage.Inspect && now-Changed>=1.2)
            { Bank+=Points.Gold; Enter(Stage.Award,now); }
        }
    }
}
