using System;
using UnityEngine;
using UnityEngine.UI;

namespace Hoard
{
    public sealed partial class Table
    {
        Theatre cast;
        Ceremony ceremony;
        public Chimes Sound {get;private set;}
        public static bool SoundButton(RoomSeat r)=>r.Phase!=RoomSeat.Hunt &&
            r.Phase!=RoomSeat.Review && !(r.State.offline && r.Open);
        RectTransform festival,ceremonyGroup,offerGroup,wideCard,sideCard;
        Font display;
        Text elderName,headline,explanation,kicker,stamp,subtitle,mode;
        Text request,rule,clock,source,advice,sample,guide;
        Text sideSource,sideTime,sideTitle,sideRule,sideHint;
        Image sideBar,sideChip;
        readonly Text[] names=new Text[2],ledgers=new Text[2];
        readonly Image[] borders=new Image[2];
        Image timeBar,colourChip;
        RawImage square;
        readonly Color wine=C("512C4B"),plum=C("372847"),deep=C("11243A");

        Text Title(string id,int x,int y,int w,int h,int size,Color colour)
        {
            var t=Words(id,x,y,w,h,size,colour);
            t.font=display;
            t.resizeTextMinSize=22;
            return t;
        }
        void Trim(int x,int y,int w,int h,Color colour)
        {
            Box("Shadow",x,y-8,w,h,C("301B31"));
            Box("Gilding",x,y,w,h,C("D79651"));
            Box("Inner",x,y,w-11,h-11,colour);
        }
        void PrepareCourt()
        {
            display=Resources.Load<Font>("BreeSerif-Regular");
            cast=new Theatre(board);
            festival=content=Rect("Festival lettering",board,0,0,1460,900);
            festival.SetAsFirstSibling();
            Sound=new Chimes(festival);
            ceremony=new Ceremony(cast,Sound);
            Box("Base",0,-351,1430,146,ink);
            mode=Words("Seat",-464,-354,435,106,29,mint,"",true);
            ceremonyGroup=content=Rect("Verdicts",festival,0,0,1460,900);
            for(int i=0;i<2;i++)
            {
                int x=i==0?-460:460;
                borders[i]=Box("Seat edge",x,-55,469,112,i==0?C("C77363"):C("44AA9C"));
                Box("Seat",x,-55,457,102,i==0?wine:jade);
                names[i]=Title("Dragon",x,-33,447,56,35,cream);
                ledgers[i]=Words("Hoard",x,-79,441,44,26,Color.white,"",true);
            }
            Trim(0,-54,419,104,plum);
            elderName=Title("Elder",0,-41,391,56,36,gold);
            kicker=Words("Discipline",0,-83,380,38,22,cream,"",true);
            Trim(0,-203,1410,173,deep);
            headline=Title("Brief",0,-173,1015,83,53,cream);
            explanation=Words("Ruling",0,-245,1025,65,34,Color.white);
            stamp=Title("Seal",590,-179,204,89,52,gold);
            subtitle=Words("Units",590,-242,193,49,23,mint,"",true);
            Box("Divider",480,-203,3,104,C("917450"),false);
            Box("Divider",-480,-203,3,104,C("917450"),false);
            guide=Words("Round",-590,-203,182,135,34,gold,"",true);

            offerGroup=content=Rect("Present",festival,0,0,1460,900);
            Trim(-480,-86,431,418,deep);
            square=Picture("Only your square",-480,-86,391,preview.texture);
            square.uvRect=new Rect(0,1,1,-1);
            sample=Title("Practice choice",-480,-224,405,95,49,gold);
            wideCard=content=Rect("Review card",offerGroup,0,0,1460,900);
            Trim(224,-86,946,418,deep);
            source=Words("Source",222,71,890,56,26,mint,"",true);
            request=Title("Find",137,-7,709,101,56,cream);
            colourChip=Jewel(-165,-6,45,gold);
            clock=Title("Clock",557,-12,207,119,65,gold);
            rule=Words("Rule",224,-99,853,96,38,Color.white);
            Box("Clock track",224,-166,810,14,plum);
            timeBar=Box("Remaining",224,-166,810,14,gold);
            timeBar.rectTransform.pivot=new Vector2(0,.5f);
            timeBar.rectTransform.anchoredPosition=new Vector2(-181,-166);
            advice=Words("Advice",224,-232,875,96,31,mint,"",true);
            // During a real hunt, keep both instructions and the actual PC
            // crop to the sides. The open middle is passthrough, not a
            // viewfinder aligned to an external camera.
            sideCard=content=Rect("Hunt card",offerGroup,454,-86,486,418);
            Trim(0,0,486,418,deep);
            sideSource=Words("Source",-49,153,327,56,28,mint,"",true);
            sideTime=Title("Seconds",156,154,120,73,51,gold);
            sideTitle=Title("Your hunt",0,70,450,93,45,cream);
            sideRule=Words("Look for",0,-23,438,92,32,Color.white);
            Box("Clock track",0,-94,415,12,plum);
            sideBar=Box("Remaining",0,-94,415,12,gold);
            sideBar.rectTransform.pivot=new Vector2(0,.5f);
            sideBar.rectTransform.anchoredPosition=new Vector2(-207.5f,-94);
            sideHint=Words("Where to present",0,-150,436,88,27,mint,"",true);
            sideChip=Jewel(-189,70,36,gold);
            content=board;
        }

        void SetFestival(bool on)
        {
            if(on && cast==null)PrepareCourt();
            if(solo.gameObject.activeSelf==on)solo.gameObject.SetActive(!on);
            if(cast!=null && festival.gameObject.activeSelf!=on)
            {
                festival.gameObject.SetActive(on);
                cast.Stage.gameObject.SetActive(on);
                Sound.SetActive(on);
            }
        }
        public void DrawRoom(RoomSeat r,bool connected,double now,double age)
        {
            if(!placed || Time.timeSinceLevelLoad<1.25f)Place();
            SetFestival(true);
            var s=r.State;
            bool hunt=r.Phase==RoomSeat.Hunt,review=r.Phase==RoomSeat.Review;
            bool award=s.phase=="award",reveal=r.Phase==RoomSeat.Reveal;
            bool brief=r.Phase==RoomSeat.Brief,waiting=r.Phase==RoomSeat.Waiting;
            bool checking=r.Phase==RoomSeat.Checking,sealedUp=r.Phase==RoomSeat.Sealed;
            bool live=hunt && (s.offline || age<=Round.Fresh);
            bool presenting=connected && (hunt || review);
            string seconds=Math.Ceiling(r.Left(now))+"s";
            string round=s.length>0?s.turn+" / "+s.length:s.turn.ToString("00");
            string self=Festival.Names[s.seat];
            string judge=s.interpret?"The Collector":"Treasure Hunter";
            ceremonyGroup.gameObject.SetActive(!presenting);
            offerGroup.gameObject.SetActive(presenting);
            ceremony.Draw(r,now,presenting);
            mode.text=!connected?"Link closed\nRelaunch from the PC":
                s.offline?"Practice   /   "+self+"\nCamera off":
                self+"   /   Room "+s.code+"\nPrivate PC judge";
            if(presenting)
            {
                bool sides=hunt && !s.offline;
                wideCard.gameObject.SetActive(!sides);
                sideCard.gameObject.SetActive(sides);
                square.enabled=!s.offline && (live || review);
                sample.text=s.offline?(s.interpret?Festival.Shapes:Festival.Treasures)[s.choice]:
                    live||review?"":"Waiting for picture";
                if(sides)
                {
                    sideSource.text=(s.sample?"SAMPLE":"PS3 EYE")+"   /   "+round;
                    sideTime.text=seconds;
                    sideBar.color=sideTime.color=r.Left(now)<6?C("FFA080"):gold;
                    sideBar.rectTransform.sizeDelta=new Vector2((float)(415*r.Left(now)/Round.Limit),12);
                    sideTitle.text=s.title;
                    sideTitle.rectTransform.anchoredPosition=new Vector2(s.interpret?0:28,70);
                    sideTitle.rectTransform.sizeDelta=new Vector2(s.interpret?450:385,93);
                    sideChip.enabled=!s.interpret;
                    if(!s.interpret && Enum.TryParse(s.prompt,out Tone tint))sideChip.color=Swatch(tint);
                    sideRule.text=s.criteria;
                    sideHint.text=r.Warning??(!string.IsNullOrEmpty(s.notice)?s.notice:s.sample?
                        "Swap on the PC. Capture the left square to review.":
                        "Stay within reach. Frame your find in the left square.");
                }
                else
                {
                    source.text=judge.ToUpperInvariant()+"   /   "+round+"   /   "+
                        (review?(s.offline?"REVIEW":s.sample?"SAMPLE REVIEW":"PRIVATE REVIEW"):"PRACTICE");
                    request.text=s.title;
                    colourChip.enabled=!s.interpret;
                    if(!s.interpret && Enum.TryParse(s.prompt,out Tone hue))colourChip.color=Swatch(hue);
                    clock.text=seconds;
                    clock.color=r.Left(now)<6?C("FFA080"):gold;
                    rule.text=s.criteria;
                    timeBar.rectTransform.sizeDelta=new Vector2((float)(810*r.Left(now)/Round.Limit),14);
                    timeBar.color=clock.color;
                    int reviewSeconds=(int)Math.Ceiling(r.ReviewLeft(now));
                    advice.text=review?s.offline?"Confirm your choice within "+reviewSeconds+"s.":
                        "Offer to the PC judge within "+reviewSeconds+"s.\nFriends see a label and charm only.":
                        "Swap to see all four treasures.";
                }
            }
            else
            {
                elderName.text=judge;
                kicker.text=s.interpret?"INTERPRETATION":"APPRAISAL";
                guide.text=s.round==0?"HOARD\n& SEEK":(award && s.final?"FINAL":"ROUND")+"\n"+round;
                for(int i=0;i<2;i++)
                {
                    var p=s.players[i];
                    string who=Festival.Names[i]+(s.seat==i?"  (You)":s.offline?"  (CPU)":"");
                    names[i].text=who+"    "+p.bank+" gold";
                    var o=p.offering;
                    ledgers[i].text=p.ready?"Ready":o!=null?o.status+"    +"+o.gold:
                        !p.joined?"Open seat":p.pending?"Under review":p.locked?"Sealed":s.phase=="lobby"?"Joined":"Searching";
                    borders[i].color=reveal && i==r.Revealing || award && s.final && p.bank>=s.players[1-i].bank?
                        gold:i==0?C("C77363"):C("44AA9C");
                }
                if(!connected)
                    Say("The council link closed","Relaunch the PC controls to reconnect.","!","OFFLINE");
                else if(reveal)
                {
                    var o=s.players[r.Revealing].offering;
                    if(o.icon?.StartsWith("seal",StringComparison.Ordinal)==true)
                        kicker.text=s.interpret?"SHAPE CHARM":"COLOUR CHARM";
                    string find=string.IsNullOrEmpty(o.label)?o.status:o.label;
                    if(!string.IsNullOrEmpty(o.colour) && Array.IndexOf(Festival.Treasures,find)<0)
                        find=o.colour+" "+find;
                    Say(Festival.Names[r.Revealing]+"   /   "+find,o.line??o.status,"+"+o.gold,"GOLD");
                }
                else if(award)
                {
                    int lead=r.Me.bank-r.Friend.bank;
                    string winner=Festival.Names[lead>0?s.seat:1-s.seat];
                    var o=r.Me.offering;
                    Say(lead==0?"A tie!":winner+(s.final?" wins the festival!":" leads!"),
                        "You   +"+o.match+" match   +"+o.speed+" speed     /     "+
                        (s.final?"Play again?":"Next · "+s.next),"+"+o.gold,"GOLD");
                }
                else if(brief)Say(s.title,s.criteria,seconds,"GET READY");
                else if(sealedUp)Say("Treasure sealed","All hush until both dragons finish.",seconds,"REMAINING");
                else if(checking)Say("A closer look…","Stay for a possible retry. The clock keeps running.","…","CHECKING");
                else Say(s.length>0?"The Hoard Festival":"A duel of hoards",s.offline?
                    "Four rounds against Juniper. Choose a treasure each hunt.":
                    !r.Friend.joined?"Open the browser seat. Show safe items within reach.":
                    waiting?"Waiting for the other dragon.":s.length>0?"Two Elders, four hunts. Earn 80 for a match and up to 20 for speed.":
                    "Find a colour within reach and offer it for gold.","30s","PER HUNT");
            }
            buttons[0].text=r.Open?award?s.final?"Rematch":"Next round":s.offline?"Play festival":"Ready up":
                hunt?s.offline?"Choose":"Capture":review?"Offer it":waiting?"Ready!":"Wait";
            buttons[1].text=review?s.offline?"Change":"Retake":hunt?"Pass":s.offline && r.Open?"Solo gems":
                Chimes.Gain>0?"Mute":"Sound on";
            buttons[2].text=s.offline && hunt?"Swap":"Centre";
            available[0]=connected && (r.Open || review && r.ReviewLeft(now)>0 || live && r.Left(now)>0);
            available[1]=connected;
            available[2]=true;
            for(int i=0;i<3;i++)buttons[i].color=available[i]?(i==0?ink:cream):C("ABBAC5");
        }
        void Say(string title,string line,string count,string units)
        {
            headline.text=title;
            explanation.text=line;
            stamp.text=count;
            subtitle.text=units;
        }
    }
}
