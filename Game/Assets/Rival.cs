using System;

namespace Hoard
{
    // Camera-free rehearsal on a standalone headset. Juniper plays scripted
    // choices, on the same clock as the human player. No network or model.
    public sealed class Rival
    {
        public readonly RoomSeat Seat=new RoomSeat();
        readonly Match game=new Match("PRACTICE",true);
        static readonly int[] Choices={1,1,1,2,2,0,3,3};
        int index,played;
        long updated=-1000;
        public Rival(){game.Joined[0]=game.Joined[1]=true;}

        public void Tick(double seconds,bool force=false)
        {
            long now=(long)(seconds*1000);
            if(!force && now-updated<75)return;
            updated=now;
            long due=game.Start+4800+(game.Number%3)*900;
            if(played!=game.Number && due<=now && game.Phase(now)=="hunt")
            {
                played=game.Number;
                game.Offer(1,played,Guid.NewGuid(),now,Choices[(played-1)%Choices.Length]);
            }
            var s=game.View(0,now);
            s.sample=s.offline=true;
            s.choice=index;
            Seat.Apply(s,seconds);
        }

        public void Act(int key,double seconds)
        {
            Tick(seconds,true);
            long now=(long)(seconds*1000);
            int round=game.Number;
            if(Seat.Open && key==1)
            {
                game.Ready(0,round,now);
                game.Ready(1,round,now);
                index=(game.Number-1)%4;
            }
            else if(Seat.Phase==RoomSeat.Hunt)
            {
                if(key==3)index=(index+1)%4;
                if(key==1)Seat.ReviewSample(seconds);
                if(key==2)game.Lock(0,round,Guid.NewGuid(),now,true);
            }
            else if(Seat.Phase==RoomSeat.Review)
            {
                if(key==2)Seat.ReviewSample(seconds);
                if(key==1)game.Offer(0,round,Guid.NewGuid(),now,index);
            }
            Tick(seconds,true);
        }
    }
}
