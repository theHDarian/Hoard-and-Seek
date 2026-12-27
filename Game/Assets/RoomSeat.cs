using System;
using UnityEngine;

namespace Hoard
{
    // The host keeps seat credentials off the headset. Only sanitized room snapshots cross the link.
    public sealed class RoomSeat
    {
        [Serializable] public sealed class Offering
        {
            public string label,status,colour;
            public int match,speed,gold;
        }
        [Serializable] public sealed class Player
        {
            public bool joined,ready,locked,pending,shown;
            public int bank;
            public Offering offering;
        }
        [Serializable] public sealed class Snapshot
        {
            public string code,phase,prompt,notice;
            public int round,seat,left;
            public Player[] players;
            public bool sample;
        }
        public const byte Lobby=0, Hunt=1, Review=2, Checking=3, Award=4,
                          Brief=5, Reveal=6, Sealed=7, Waiting=8;
        public Snapshot State {get;private set;}
        public Player Me=>State.players[State.seat];
        public Player Friend=>State.players[1-State.seat];
        public byte Phase {get;private set;}
        public byte Post {get;private set;}
        public int PostRound {get;private set;}
        public byte[] Still {get;private set;}
        public double Updated {get;private set;}
        public double Began {get;private set;}
        public string Warning {get;private set;}
        double reviewAt;
        public double Left(double now)=>Math.Max(0,State.left*.001-(now-Updated));
        public bool Open=>Phase==Lobby||Phase==Award;
        public int Revealing=>State.players[1].offering!=null ? 1 : 0;
        public void Apply(string json,double now)
        {
            var s=JsonUtility.FromJson<Snapshot>(json);
            if(s==null || s.players==null || s.players.Length!=2 || (uint)s.seat>1)
                throw new FormatException();
            foreach(var p in s.players) if(!p.shown)p.offering=null;
            bool same=State!=null && s.round==State.round;
            State=s; Updated=now;
            byte next=s.phase switch {
                "lobby"=>Me.ready?Waiting:Lobby,
                "brief"=>Brief,
                "hunt"=>Me.pending?Checking:Me.locked?Sealed:
                    same && Phase==Review && now-reviewAt<Round.ReviewSeconds?Review:Hunt,
                "judging"=>Checking,
                "reveal"=>Reveal,
                "award"=>Me.ready?Waiting:Award,
                _=>throw new FormatException()
            };
            if(next==Hunt && (!same || Phase!=Hunt)){Began=now; Warning=null;}
            Phase=next;
            if(next!=Review && Post!=3) Clear();
        }
        public void Act(int key,double now,byte[] frame,double frameAt)
        {
            if(State==null || Post!=0 || now-Updated>2) return;
            if(Open && key==1) Post=1;
            else if(Phase==Hunt && key==2) Post=2;
            else if(Phase==Hunt && key==1 && Left(now)>0)
            {
                if(frameAt<Began || now-frameAt>Round.Fresh){Warning="Wait for a fresh image.";return;}
                Warning=Pigment.Quality(frame);
                if(Warning!=null)return;
                Still=(byte[])frame.Clone();
                Phase=Review; reviewAt=now;
            }
            else if(Phase==Review && key==2){Clear();Began=now;Phase=Hunt;}
            else if(Phase==Review && key==1 && Left(now)>0 && now-reviewAt<Round.ReviewSeconds)
                Post=3;
            if(Post!=0){PostRound=State.round;Phase=Checking;}
        }
        public void Sent(){Post=0;Clear();}
        public void Clear(){if(Still!=null)Array.Clear(Still,0,Still.Length);Still=null;}
        public void Cancel()
        {
            if(Phase==Review) Phase=Hunt;
            if(Post!=3)Clear();
        }
        public byte[] Reply()
        {
            var s=State;
            var data=new byte[16];
            data[0]=Phase; data[1]=Post;
            data[2]=(byte)(s.players[0].offering!=null?1:0);
            data[3]=(byte)(s.players[1].offering!=null?1:0);
            Buffer.BlockCopy(BitConverter.GetBytes(Post==0?s.round:PostRound),0,data,4,4);
            for(int i=0;i<2;i++)Buffer.BlockCopy(BitConverter.GetBytes(s.players[i].bank),0,data,8+4*i,4);
            return data;
        }
    }
}
