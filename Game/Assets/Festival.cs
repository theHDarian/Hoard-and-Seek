using System;

namespace Hoard
{
    // A brief chooses the evidence to request. Only the rules assign grades.
    // These types are shared by the room host and the offline practice table.
    public enum Brief { Red, Blue, Green, Yellow, Shield, Wand }

    public readonly struct Finding
    {
        public readonly string Label, Colour, Line, Icon;
        public readonly Grade? Value;
        public readonly bool Retry;
        public Finding(string label, Grade? grade, string colour, string line="", string icon="", bool retry=false)
        {
            Label=label; Value=grade; Colour=colour; Line=line; Icon=icon; Retry=retry;
        }
    }

    public static class Festival
    {
        public const int Length=4;
        public const int Beat=3800;
        public static readonly string[] Names={"Ember","Juniper"};
        public static readonly string[] Treasures={"Ruby apple","Sapphire mug","Jade book","Golden crown"};
        public static readonly string[] Shapes={"Quill","Bangle","Mirror","Button"};
        static readonly string[] Icons={"apple","mug","book","crown","rod","ring","paddle","disc"};

        public static Brief Request(int number,bool festival)
        {
            int n=Math.Max(number-1,0);
            if(!festival)return (Brief)(n%4);
            if(n%2==0)return (Brief)(n/2%4);
            return n%4==1?Brief.Shield:Brief.Wand;
        }
        public static string Title(Brief b) => b==Brief.Shield?"A tiny knight's shield":
            b==Brief.Wand?"A fairy's wand":"Something "+b.ToString().ToLowerInvariant();
        public static string Criteria(Brief b) => b==Brief.Shield?"Show a broad face that covers the middle.":
            b==Brief.Wand?"Show a long, narrow shape with a free tip.":
            "Show this colour on all or a large part of an item.";
        public static Finding Shape(Brief b,string shape,string body,string tip)
        {
            if(b<Brief.Shield || b>Brief.Wand ||
               (shape!="broad" && shape!="slender" && shape!="unclear") ||
               (body!="filled" && body!="open" && body!="unknown") ||
               (tip!="yes" && tip!="no" && tip!="unknown"))return default;
            if(shape=="unclear" || (b==Brief.Shield?body:tip)=="unknown")
                return new Finding("",null,"",retry:true);
            bool narrow=shape=="slender", open=body=="open", end=tip=="yes";
            // Observations become symbolic seals. Only explicit inventory
            // choices have a literal model. A hole need not be a bracelet.
            string icon=narrow?"sealslim":open?"sealopen":end?"sealhandle":"sealsolid";
            if(b==Brief.Shield)
            {
                if(narrow)return new Finding("Narrow shape",Grade.Absent,"",
                    "A touch narrow. Which whisker shall we protect?",icon);
                if(open)return new Finding("Open middle",Grade.Partial,"",
                    "A splendid wide rim! Alas, the arrows have found the middle.",icon);
                return new Finding("Broad, filled face",Grade.Strong,"",
                    "Wide and covered in the middle. Even the whiskers are safe!",icon);
            }
            if(narrow && end)return new Finding("Slender, free tip",Grade.Strong,"",
                "Long, slim, and a tip for directing spells. Mind my books!",icon);
            if(end)return new Finding("Broad, free tip",Grade.Partial,"",
                "A useful tip, though that broad body may stir up a gale.",icon);
            if(narrow)return new Finding("Slender, no tip",Grade.Partial,"",
                "Slender enough. Where do the sparks come out?",icon);
            return new Finding("Broad, no tip",Grade.Absent,"",
                "Rather wide, and I see no tip. Perhaps a spellbook cover?",icon);
        }

        public static Finding Sample(Brief request,int i)
        {
            if((uint)i>=4)throw new ArgumentOutOfRangeException();
            if(request<Brief.Shield)
            {
                var grade=(int)request==i?Grade.Strong:(int)request==i-1?Grade.Partial:Grade.Absent;
                return new Finding(Treasures[i],grade,((Tone)i).ToString().ToLowerInvariant(),icon:Icons[i]);
            }
            var f=Shape(request,i==0?"slender":"broad",i==1?"open":"filled",i==0||i==2?"yes":"no");
            return new Finding(Shapes[i],f.Value,"",f.Line,Icons[i+4]);
        }
        public static string Remark(Brief b, Finding f, int seat)
        {
            if(!string.IsNullOrEmpty(f.Line))return f.Line;
            string tone=b.ToString().ToLowerInvariant();
            if(f.Value==Grade.Strong)return seat==0?"A blaze of "+tone+"! Make room in the vault!":
                "Pure "+tone+"! My golden glass is quite dazzled.";
            if(f.Value==Grade.Partial)return seat==0?"A streak of "+tone+"! Worth a few coins.":
                "I spy a patch of "+tone+". A little gold for a little colour!";
            return seat==0?"I see no stroke of "+tone+". A rare find all the same.":
                "I polished my lens twice. Where did the "+tone+" go?";
        }
    }

    // Public wire data. A hidden offering has no label, icon, remark or points.
    [Serializable] public sealed class Offering
    {
        public string label,status,colour,line,icon;
        public int match,speed,gold;
    }
    [Serializable] public sealed class SeatView
    {
        public bool joined,ready,locked,pending,shown;
        public int bank;
        public Offering offering;
    }
    [Serializable] public sealed class Snapshot
    {
        public string code,phase,prompt,notice,title,criteria,next;
        public int round,seat,left,turn,length,beat,elapsed,choice;
        public SeatView[] players;
        public bool sample,interpret,final,offline;
    }
}
