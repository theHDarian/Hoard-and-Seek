using System;
using Hoard;

static class ColourChecks
{
    public static void Run(Action<bool,string> check, byte[] red)
    {
        var g=new ColourRound();
        void Key(int key,double t)=>g.Act(key,t,red,t);
        void Begin(double now)
        {
            Key(1,now);
            g.Tick(now+6.2);
            g.Tick(now+8);
        }
        void Finish(double now)
        {
            g.Tick(now);g.Tick(now+6);g.Tick(now+16);
        }
        Begin(0);
        check(g.Colour==0 && g.Phase==Visit.Hunt && g.Left(8)==30,"clock begins after departure");
        Key(1,9);
        g.Act(1,10,red,9.1);
        check(g.Phase==Visit.Frame && g.Notice!=null,"reject stale frame");
        g.Act(1,10,new byte[Pigment.Bytes],10);
        check(g.Phase==Visit.Frame && g.Notice.Contains("dark"),"reject dark frame");
        Key(1,11);Key(2,12);
        check(g.Phase==Visit.Frame && g.Left(12)==26,"retake keeps deadline");
        Key(1,13);Key(1,14);
        g.Observe(1,ColourResult.Unclear,"other",15);
        check(g.Phase==Visit.Frame && g.Left(15)==23,"unclear returns to framing");
        Key(1,16);Key(1,17);
        g.Observe(1,ColourResult.Miss,"grey",18);
        check(g.Outcome==ColourResult.None,"stale judge response ignored");
        g.Observe(2,ColourResult.Strong,"red",20);
        g.Observe(2,ColourResult.Miss,"other",20);
        g.Tick(20);g.Tick(23);
        check(g.Phase==Visit.Reunion && g.Mine.Gold==95 && g.Bank==0,"capture time locked, no early payout");
        g.Tick(29);
        check(g.Phase==Visit.Podium && g.Bank==0,"podium before payout");
        g.Tick(39);g.Tick(50);
        check(g.Phase==Visit.Result && g.Bank==95 && g.OtherBank==94,"payout once");
        Begin(51);
        check(g.Colour==1 && g.Phase==Visit.Hunt && g.Mine.Gold==0 && !g.Submitted &&
              g.Seen==null && g.Bank==95,"new colour and no stale verdict");
        Key(1,60);Key(1,62);Key(1,63);
        g.Observe(3,ColourResult.Miss,"red",64);
        g.Tick(66);Key(2,67);
        check(g.Phase==Visit.Wait && !g.FriendReady(67),"clear miss sealed until other seat finishes");
        Finish(71);
        check(g.Bank==95 && g.Mine.Gold==0 && g.OtherBank==187,"no speed for a miss");
        Begin(100);Key(1,109);Key(1,111);Key(1,112);g.Tick(125);
        check(g.Phase==Visit.Wait && g.Outcome==ColourResult.Error,"judge timeout is a service error");
        Finish(128);
        Begin(160);Key(1,169);Key(1,195);Key(1,198);
        g.Observe(5,ColourResult.Partial,"red",200);
        g.Tick(201); Finish(204);
        check(g.Mine.Match==40 && g.Mine.Speed==2,"confirm on deadline and finish judging later");
        Begin(230);Key(1,240);Key(1,241);Key(1,268.001);
        check(g.Phase==Visit.Wait && g.Outcome==ColourResult.Timeout,"no late confirmation");
        Finish(271);
        Begin(310);Key(3,319);g.Tick(323);
        check(g.Phase==Visit.Wait && g.Outcome==ColourResult.Pass,"pass waits for friend");
        Finish(330);
        check(g.Phase==Visit.Result && g.Mine.Gold==0 && g.Bank==137,"pass never pays twice");
    }
}
