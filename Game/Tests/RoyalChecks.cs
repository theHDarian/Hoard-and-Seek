using System;
using Hoard;

static class RoyalChecks
{
    public static void Run(Action<bool,string> check,byte[] red)
    {
        var g=new ColourRound(royal:true);
        void Key(int key,double when)=>g.Act(key,when,red,when);
        for(int i=0;i<3;i++)
        {
            for(int mask=0;mask<8;mask++)
            {
                int expected=((mask&1)==0?0:i==1?25:20)+((mask&2)==0?0:i==1?15:20)+((mask&4)==0?0:10);
                check(ColourRound.Marks(i,mask)==expected,"Commission "+i+" evidence mask "+mask);
            }
        }
        check(ColourRound.SelectFavourite(55,54,44,2,1)==0,"merit outranks speed");
        check(ColourRound.SelectFavourite(50,50,9.12,9.11,0)==1,"raw capture breaks equal merit");
        check(ColourRound.SelectFavourite(50,50,7,7,1)==1 &&
              ColourRound.SelectFavourite(50,50,7,7,2)==0,"exact tie rotates priority");
        Key(30,0);Key(10,0);Key(43,0);
        check(g.Phase==Visit.Gather,"reject foreign pickers");
        void Begin(int key,double start)
        {
            Key(key,start);g.Tick(start+10);g.Tick(start+12);
            check(g.Phase==Visit.Hunt && g.Left(start+12)==45 && !g.Paired && !g.Submitted &&
                  g.Winner==-1 && g.Bonus==0 && g.Decree==null && g.Case(0)==0,"45s hunt and clean state");
        }
        Begin(1,0);
        check(g.PropIndex==3 && g.Commission==0,"crown and paper rival");
        Key(1,13);Key(1,14);Key(1,15);
        g.Examine(1,4,0,17);
        check(g.Phase==Visit.Frame && g.Left(17)==40,"unclear retains time");
        Key(1,20);Key(1,21);
        g.Examine(1,8,3,22);
        g.Examine(2,15,9,23);
        g.Examine(2,8,3,23);
        g.Tick(24);g.Tick(27);g.Tick(33);g.Tick(36);
        check(g.Phase==Visit.Question && g.Speaker==0 && g.Physical(0)==50 && g.Charm==9 &&
              g.Mine.Speed==16 && g.Bank==0 && g.OtherBank==0,"immutable confirmed marks before case");
        void Pitch(int seat,double now,int wit,int logic)
        {
            g.Dialogue(g.Number,seat,Visit.Question,"Case?",0,0,now);
            g.Present(g.Number,seat,"Royal test",now+1);
            g.Dialogue(g.Number,seat,Visit.Pitch,"Forgery",4,2,now+2);
            g.Dialogue(g.Number,seat,Visit.Pitch,"So be it.",wit,logic,now+2);
            g.Dialogue(g.Number,seat,Visit.Pitch,"Repeat",0,0,now+3);
            g.Tick(now+5);
            check(g.Phase==Visit.Reward && g.Words=="So be it.","single accepted trial");
            g.Tick(now+14);
        }
        Pitch(0,36,2,2);
        check(g.Speaker==1 && g.Mine.Match==80 && g.Mine.Speed==16 && g.Case(0)==15 && g.Craft(0)==15,
              "royal top bands");
        Pitch(1,50,1,1);
        check(g.Phase==Visit.Deliberation && g.Winner==0 && g.Friend.Match==40 &&
              g.Bank==0 && g.Bonus==0,"winner locked before proclamation");
        g.Dialogue(0,1,Visit.Deliberation,"Rival",0,0,65);
        g.Dialogue(1,0,Visit.Deliberation,"Stale",0,0,65);
        g.Dialogue(0,0,Visit.Deliberation,"Change award",1,1,65);
        check(g.Decree==null,"reject stale, rival and scoring lines");
        g.Dialogue(0,0,Visit.Deliberation,"Our decree.",0,0,66);
        g.Dialogue(0,0,Visit.Deliberation,"Repeal.",0,0,67);
        g.Tick(69);
        check(g.Phase==Visit.Proclamation && g.Bonus==20 && g.OtherBonus==0 && g.Decree=="Our decree.",
              "one fixed favour and flavour line");
        g.Tick(76);g.Tick(80);
        check(g.Phase==Visit.Result && g.Bank==116 && g.OtherBank==53 && g.Winner==0,
              "banks once and keeps winner");
        Begin(1,90);
        check(g.Commission==1 && g.PropIndex==1,"auto vessel");
        Key(1,103);Key(1,147);Key(1,147);
        g.Examine(3,8,2,148);
        g.Tick(150);g.Tick(153);g.Tick(159);g.Tick(162);
        check(g.Submitted && g.Mine.Gold==0 && g.Physical(0)==0,"deadline and no free speed on miss");
        Pitch(0,162,2,0);
        check(g.Mine.Match==0 && g.Craft(0)==0,"no points for imagination alone");
        g.Tick(193);g.Tick(202);g.Tick(210);
        check(g.Phase==Visit.Proclamation && g.Winner==1 && g.Decree!=null && g.OtherBonus==20,
              "silent rival and writer fallback");
        g.Tick(217);
        check(g.Bank==116 && g.OtherBank==138,$"rival retains marks plus favour {g.Bank} {g.OtherBank} {g.Phase} {g.Friend.Match} {g.Friend.Speed}");
        Begin(1,230);
        check(g.Commission==2 && g.PropIndex==2,"auto wand");
        Key(1,243);Key(1,244);Key(1,245);
        g.Examine(4,9,2,246);
        g.Tick(248);g.Tick(255);g.Tick(261);g.Tick(264);Key(3,265);g.Tick(274);
        check(g.Speaker==1 && g.Mine.Match==20,"decline retains physical score");
        Pitch(1,274,0,0);
        check(g.Winner==0,"equal merit favours quicker capture in play");
        foreach(int reason in new[]{4,5,6,7,16})
        {
            g=new ColourRound(royal:true);
            Begin(42,0);
            if(reason==6)Key(3,13);
            else if(reason!=7)
            {
                Key(1,13);Key(1,14);Key(1,15);g.Examine(1,reason,0,16);
            }
            g.Tick(58);g.Tick(61);g.Tick(67);g.Tick(70);
            check(!g.Submitted && g.Speaker==1 && g.Phase==Visit.Question && g.Mine.Gold==0,
                "pass, timeout or invalid evidence never locks out Juniper "+reason);
        }
    }
}
