using System;
using Hoard;

static class ColourChecks
{
    public static void Run(Action<bool,string> check, byte[] red)
    {
        RoyalChecks.Run(check,red);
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

        foreach(var use in new[]{ShieldUse.Cover,ShieldUse.Catch,ShieldUse.Parry,(ShieldUse)255})
        {
            g=new ColourRound(true);
            Key(16,0);
            check(g.Phase==Visit.Gather && !g.Paired,"shield rejects Appraisal picker");
            Key(1,0);g.Tick(9);
            check(g.Phase==Visit.Brief,"knight stays for his introduction");
            g.Tick(9.6);g.Tick(12);
            Key(1,13);Key(1,14);Key(1,15);
            g.ObserveShield(1,ShieldUse.Unknown,16);
            check(g.Phase==Visit.Frame && g.Left(16)==26,"shield retry keeps clock");
            Key(1,18);Key(1,19);
            g.ObserveShield(1,ShieldUse.Cover,20);
            g.ObserveShield(2,use,21);
            g.ObserveShield(2,ShieldUse.Cover,21);
            g.Tick(22);g.Tick(26);g.Tick(32);g.Tick(45);
            check(g.Phase==Visit.Podium && g.Bank==0,"time for both knight demonstrations");
            g.Tick(46);g.Tick(49);
            int match=use==ShieldUse.Cover?80:use==(ShieldUse)255?0:40;
            check(g.Phase==Visit.Result && g.OtherBank==91 && g.Mine.Match==match &&
                  g.Bank==(match==0?0:match+16) && (match==0?g.Outcome==ColourResult.Error:g.Use==use),
                  "knight observes once with capture bonus "+use);
            Key(1,50);
            check(g.Prompt==ColourRound.ShieldPrompt && g.Use==ShieldUse.Unknown && g.PropIndex==0 &&
                  !g.Submitted && !g.Paired,"shield replay stays in mode and changes Juniper's find");
        }
        void Trial()
        {
            g=new ColourRound(true,true);
            Key(1,0);g.Tick(10);g.Tick(12);
            Key(1,13);Key(1,14);Key(1,15);
            g.ObserveShield(1,ShieldUse.Cover,16);
            g.Tick(18);g.Tick(26);g.Tick(32);g.Tick(46);
        }
        Trial();
        check(g.Phase==Visit.Question && g.Speaker==0 && g.Mine.Gold==99 && g.Bank==0,
              "a perfect shield still gets a question");
        g.Dialogue(1,0,Visit.Question,"Old?",0,0,47);
        g.Dialogue(0,1,Visit.Question,"Other?",0,0,47);
        g.Present(0,0,"Too soon",47);
        check(g.Words==null && g.Phase==Visit.Question,"stale questions and early pitches ignored");
        g.Dialogue(0,0,Visit.Question,"How?",0,0,48);
        g.Present(0,0,"<b>oops",49);
        g.Present(0,0,new string('x',97),49);
        check(g.Phase==Visit.Question,"no rich text or oversized captions");
        g.Present(0,0,"A rolling fortress",49);
        g.Dialogue(0,0,Visit.Pitch,"Bad",3,2,50);
        g.Dialogue(0,0,Visit.Pitch,"Clever",2,2,50);
        g.Dialogue(0,0,Visit.Pitch,"Repeat",0,0,51);
        Key(7,51);g.Tick(52);
        check(g.Phase==Visit.Pitch && g.Emote==7 && g.Bonus==0,"public pitch before reward");
        g.Tick(53);g.Tick(54);
        check(g.Phase==Visit.Reward && g.Words=="Clever" && g.Bonus==20 && g.Mine.Gold==99,
              "only the first valid response can add up to twenty");
        g.Tick(58);Key(3,59);
        check(g.Phase==Visit.Question && g.Speaker==1 && g.Emote==0,"Juniper cannot be skipped by a stale decline");
        g.Dialogue(0,1,Visit.Question,"Pages?",0,0,59);
        g.Present(0,1,"Page armour",60);
        g.Dialogue(0,1,Visit.Pitch,"Good",1,2,61);
        g.Tick(64);g.Tick(69);g.Tick(70);
        check(g.Bank==119 && g.OtherBank==106 && g.Phase==Visit.Result && g.Words==null,
              "base and bonus bank once for both");
        Key(1,71);
        check(g.Number==1 && g.Bank==119 && g.Bonus==0 && g.OtherBonus==0,"replay preserves banks only");
        Trial();Key(3,47);g.Tick(52);g.Tick(59);
        check(g.Bonus==0 && g.Speaker==1 && g.Words!=null,"decline keeps base and missing question falls back");
        g.Present(0,1,"A wall of paper",60);
        g.Dialogue(0,1,Visit.Pitch,"Good",2,2,61);
        g.Tick(64);
        check(g.Overtook && g.Gain==12,"a rival can overtake with a bonus");
        g.Tick(69);
        check(g.Bank==99 && g.OtherBank==111,"no penalty for declining");
        Trial();g.Tick(140);g.Tick(145);g.Tick(162);g.Tick(167);
        check(g.Phase==Visit.Result && g.Bank==99 && g.OtherBank==91,"both clients idle keep original marks");
        Trial();g.Tick(52);g.Present(0,0,"A wall",53);g.Tick(69);
        g.Dialogue(0,0,Visit.Pitch,"Late",2,2,70);
        check(g.Bonus==0 && g.Phase==Visit.Reward,"late model cannot pay out");
        check(ColourRound.Odds(0,0)==0 && ColourRound.Odds(0,2)==15 &&
              ColourRound.Odds(1,3)==25 && ColourRound.Odds(2,4)==40 &&
              ColourRound.Odds(3,4)==60 && ColourRound.Odds(2,2)==80,"adaptive table ignores speed");
        void Story(int key,int start,ColourResult answer,int draw,int expected)
        {
            Key(key,start);g.Tick(start+10);g.Tick(start+12);
            Key(1,start+13);Key(1,start+14);Key(1,start+15);
            g.Interpret(g.Request-1,ColourResult.Strong,1,"Stale",start+16);
            g.Interpret(g.Request,answer,7,"Test",start+17);
            g.Interpret(g.Request,ColourResult.Strong,9,"Late",start+17);
            g.Tick(start+18);g.Tick(start+28);g.Tick(start+34);
            check(g.Phase==Visit.Podium && g.Charm==7 && g.Seen=="Test" && g.Outcome==answer &&
                  g.DefenceChance==expected,"ruling and chance for guest "+g.Guest);
            g.Tick(start+48,draw);
            check(g.Phase==(draw<expected?Visit.Question:Visit.Result),"one invitation for the table");
            if(g.Hearing)
            {
                g.Tick(start+55);Key(3,start+56);g.Tick(start+61);
                check(g.Speaker==1 && g.Phase==Visit.Question,"both players invited even on a miss");
                g.Tick(start+78);g.Tick(start+83);
            }
        }
        g=new ColourRound(stories:true);
        Key(ColourRound.FirstGuest+6,0);Key(10,0);
        check(g.Phase==Visit.Gather && !g.Paired,"guest picker rejects invalid and Appraisal selections");
        Story(1,0,ColourResult.Miss,79,80);
        check(g.Guest==1 && g.Bank==0 && g.OtherBank==50,"fairy accepts a miss and keeps the rival's partial");
        Story(1,100,ColourResult.Partial,0,0);
        Story(1,200,ColourResult.Strong,15,15);
        Story(1,300,ColourResult.Strong,39,40);
        Story(1,400,ColourResult.Miss,0,0);
        Story(1,500,ColourResult.Strong,14,15);
        check(g.Guest==0 && g.Number==5,"six-guest tour wraps to the knight");
        Story(ColourRound.FirstGuest+5,600,ColourResult.Strong,0,0);
        check(g.Guest==5 && g.PropIndex==2,"guest selection overrides rotation");
        foreach(bool pass in new[]{true,false})
        {
            g=new ColourRound(stories:true);
            Key(31,0);g.Tick(10);g.Tick(12);
            if(pass)Key(3,13);
            g.Tick(43);g.Tick(46);g.Tick(52);g.Tick(66,0);
            check(g.Phase==Visit.Result && g.Bank==0 && g.DefenceChance==0,"no hearing without a local offering");
        }
        foreach(bool pass in new[]{true,false})
        {
            g=new ColourRound(true);
            Key(1,0);g.Tick(10);g.Tick(12);
            if(pass)Key(3,13);
            g.Tick(43);g.Tick(46);g.Tick(52);g.Tick(66);
            check(g.Phase==Visit.Result && g.Bank==0 && g.OtherBank==91 &&
                  g.Outcome==(pass?ColourResult.Pass:ColourResult.Timeout),"skip knight trial without an offering");
        }
    }
}
