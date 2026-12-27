// Run the Unity seat state machine outside the Editor. Android tests exercise the real JsonUtility.
using Hoard;
using System;
using System.Text.Json;

namespace UnityEngine
{
    static class JsonUtility
    {
        public static T FromJson<T>(string json) =>
            JsonSerializer.Deserialize<T>(json,new JsonSerializerOptions{IncludeFields=true});
    }
}

static class SeatChecks
{
    public static void Run(Action<bool,string> check)
    {
        var training=new Rival();
        training.Tick(0);
        training.Act(1,0);
        training.Tick(3);
        training.Act(3,3.1);
        training.Act(1,3.5);
        check(training.Seat.Phase==RoomSeat.Review && training.Seat.State.choice==1 &&
              training.Seat.Still==null,"Offline choice needs no frame");
        check(training.Seat.ReviewLeft(4)==14.5,"Review expires before a long hunt ends");
        training.Act(2,4);
        training.Act(1,4.5);training.Act(1,5);
        check(training.Seat.Phase==RoomSeat.Sealed && !training.Seat.Me.shown,"Computer waits its turn");
        training.Tick(13);
        check(training.Seat.Phase==RoomSeat.Reveal && training.Seat.Me.offering.match==40,"Practice uses shared rules");
        training.Tick(24);
        check(training.Seat.Phase==RoomSeat.Award && training.Seat.Me.bank>40,"Offline practice pays once");
        var seat=new RoomSeat();
        string Snapshot(string phase="hunt",bool locked=false,bool pending=false,int left=15000,
                        int bank=0,bool shown=false,string notice=null) =>
            JsonSerializer.Serialize(new {phase,round=1,seat=0,prompt="Red",left,notice,players=new object[]{
                new {joined=true,locked,pending,bank,shown,offering=new {label="apple",gold=88}},
                new {joined=true,bank=0}}});
        var frame=new byte[Pigment.Bytes];
        for(int i=0;i<frame.Length;i+=3)frame[i]=215;
        seat.Apply(Snapshot("lobby"),0);
        seat.Act(1,0,null,0);
        check(seat.Reply()[1]==1,"Ready request");
        seat.Sent();
        seat.Apply(Snapshot(),1);
        seat.Act(1,1.3,frame,.97);
        check(seat.Phase==RoomSeat.Hunt,"Discard pre-hunt image");
        seat.Act(1,1.4,frame,1.3);
        frame[0]=0;
        check(seat.Still[0]==215 && seat.Phase==RoomSeat.Review,"Room freezes privately");
        var retained=seat.Still;
        seat.Act(2,1.7,null,0);
        check(seat.Phase==RoomSeat.Hunt && retained[0]==0 && seat.Post==0,"Retake zeroes old crop");
        seat.Apply(Snapshot(),2);
        seat.Act(1,2.1,frame,2);
        seat.Act(1,2.5,null,0);
        check(seat.Post==3 && seat.Still!=null && seat.PostRound==1,"Confirm once for this round");
        seat.Sent();
        seat.Apply(Snapshot(locked:true,pending:true),3);
        check(seat.Phase==RoomSeat.Checking && seat.Still==null && seat.Me.offering==null,"Private check after discard");
        seat.Apply(Snapshot(left:2000,notice:"Try again"),4);
        check(seat.Phase==RoomSeat.Hunt && seat.Left(5)==1 && seat.State.notice=="Try again","Retry with original deadline");
        seat.Act(1,4.5,frame,4.4);
        check(seat.ReviewLeft(5)==1 && seat.ReviewLeft(6.1)==0,"Brief review respects original hunt deadline");
        seat.Apply(Snapshot("judging",left:0),6);
        check(seat.Still==null && seat.Post==0,"Discard review at deadline");
        seat.Apply(Snapshot("reveal",shown:true),7);
        check(seat.Reply()[2]==1 && seat.Reply()[3]==0 && seat.Me.bank==0,"Reveal one at a time");
        seat.Apply(Snapshot("award",bank:88,shown:true),12);
        check(seat.Phase==RoomSeat.Award && BitConverter.ToInt32(seat.Reply(),8)==88,"Server owns final bank");
    }
}
