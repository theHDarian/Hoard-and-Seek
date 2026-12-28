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
            g.Tick(now);g.Tick(now+6);g.Tick(now+18);
        }
        Begin(0);
        check(g.Prompt==0 && g.Phase==Visit.Hunt && g.Left(8)==30,"clock begins after departure");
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
        check(g.Prompt==1 && g.Phase==Visit.Hunt && g.Mine.Gold==0 && !g.Submitted &&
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
        check(g.Prompt==4 && g.PropIndex==0,"round hunt reuses the apple reveal");
        check(g.Phase==Visit.Wait && g.Outcome==ColourResult.Timeout,"no late confirmation");
        Finish(271);
        check(g.Friend.Match==40 && g.Friend.Gold==54,"apple is nearly round");
        Begin(310);Key(3,319);g.Tick(322);
        check(g.Phase==Visit.Wait && g.Outcome==ColourResult.Pass,"pass waits for friend");
        Finish(332);
        check(g.Phase==Visit.Result && g.Mine.Gold==0 && g.Bank==137,"pass never pays twice");
        check(g.Prompt==5 && g.PropIndex==2 && g.Friend.Gold==91,"rectangle hunt scores the book");
        Begin(350);
        check(g.Prompt==6 && g.Number==6 && g.Paired,"automatic rotation reaches red and round");
        g=new ColourRound();
        Key(24,0);check(g.Phase==Visit.Gather,"ignore unknown prompt");
        Key(14,1);g.Tick(7.2);g.Tick(9);Key(15,10);
        check(g.Prompt==4 && g.Phase==Visit.Hunt,"choose a shape and lock it at briefing");
        Key(1,11);Key(1,12);Key(1,13);g.Observe(1,ColourResult.Unclear,"other",14);
        check(g.Notice.Contains("outline") && g.Left(14)==25,"shape retry keeps the original clock");
        Key(1,15);Key(1,16);g.Observe(2,ColourResult.Partial,"green",17);g.Tick(19);
        Finish(23);
        check(g.Mine.Gold==56 && g.Bank==56,"shape grading uses capture time");
        Key(13,42);
        check(g.Prompt==3 && g.Bank==56 && g.Phase==Visit.Brief,"manual replay preserves hoard");
        for(int pair=0;pair<8;pair++)
        {
            g=new ColourRound();
            Key(16+pair,0);g.Tick(6.2);g.Tick(8);
            check(g.Paired && g.ColourIndex==pair/2 && g.ShapeIndex==4+pair%2,"pair selection "+pair);
            Key(1,9);Key(1,14);Key(1,15);
            g.Observe(1,ColourResult.Strong,"red",17,ColourResult.Partial);
            g.Tick(18);Finish(26);
            check(g.Phase==Visit.Result && g.Mine.Match==60 && g.Mine.Speed==16 && g.Bank==76,
                  "two attributes and one speed bonus "+pair);
            if(pair==0)check(g.FriendColour==Grade.Strong && g.FriendShape==Grade.Partial && g.OtherBank==74,
                            "bitten apple earns colour plus partial shape");
            if(pair==1)check(g.FriendColour==Grade.Absent && g.FriendShape==Grade.Strong && g.OtherBank==51,
                            "book earns shape only for red rectangle");
            Begin(46);
            check(g.Prompt==(7+pair)%14 && g.Bank==76 && !g.Submitted &&
                  g.MyShape==Grade.Absent && g.MyColour==Grade.Absent,"pair replay clears grades "+pair);
        }
        for(int colour=1;colour<=3;colour++)for(int shape=1;shape<=3;shape++)
        {
            g=new ColourRound();
            Key(16,0);g.Tick(6.2);g.Tick(8);Key(1,9);Key(1,17);Key(1,18);
            g.Observe(1,(ColourResult)colour,"other",19,(ColourResult)shape);
            g.Tick(21);Finish(24);g.Tick(110);
            int match=(colour+shape-2)*20;
            check(g.Submitted && g.Mine.Match==match && g.Bank==match+(match>0?14:0) &&
                  Score.Attribute(g.MyColour)==20*(colour-1) && Score.Attribute(g.MyShape)==20*(shape-1),
                  $"separate colour {colour} and shape {shape}");
        }
        g=new ColourRound();
        Key(16,0);g.Tick(6.2);g.Tick(8);Key(1,9);Key(1,10);Key(1,11);
        g.Observe(1,ColourResult.Unclear,"other",12);
        check(g.Phase==Visit.Frame && g.Left(12)==26,"unclear pair retries with original deadline");
        Key(1,14);Key(1,15);
        g.Observe(1,ColourResult.Strong,"red",16,ColourResult.Strong);
        g.Observe(2,ColourResult.Strong,"red",17);
        g.Tick(18);Finish(22);
        check(g.Outcome==ColourResult.Error && g.Bank==0,"stale and incomplete pairs never award");
    }
}
