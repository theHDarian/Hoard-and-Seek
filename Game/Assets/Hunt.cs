using System;
using UnityEngine;
using UnityEngine.InputSystem;
using ByteDance.PICO.XR;

namespace Hoard
{
    public sealed class Hunt : MonoBehaviour
    {
        public Texture2D hunter;
        public Font font;
        public Material coin;
        readonly Round round=new Round();
        readonly byte[] live=new byte[Pigment.Bytes];
        OfferingLink link;
        Table table;
        Texture2D feed;
        double frameAt=-100, settle=-1, lastAction=-10, previousFrame=-1;
        Stage shown;
        bool paused;
        int demoIndex;
        Rival practice;
        readonly HandAimState[] hands=new HandAimState[2];
        readonly bool[] armed=new bool[2];
        static double Now => Time.realtimeSinceStartupAsDouble;
        void Start()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            PXR_Manager.EnableVideoSeeThrough=true;
#endif
            feed=new Texture2D(Pigment.Side,Pigment.Side,TextureFormat.RGB24,false);
            feed.wrapMode=TextureWrapMode.Clamp;
            table=new Table(Camera.main, font, hunter, coin, feed);
            link=new OfferingLink(round,Act,Frame);
            if(link.Demo)practice=new Rival();
            table.Place();
        }

        void Frame(byte[] frame,double when)
        {
            if(paused || when<=frameAt || Now-when>Round.Fresh) return;
            if(link.Room!=null ? link.Room.Phase!=RoomSeat.Hunt || when<link.Room.Began :
                round.Phase!=Stage.Hunt || when<round.Began) return;
            Buffer.BlockCopy(frame,0,live,0,live.Length);
            frameAt=when;
            feed.LoadRawTextureData(live); feed.Apply(false);
        }

        void Forget()
        {
            frameAt=-100;
            settle=-1;
            Array.Clear(live,0,live.Length);
            feed.LoadRawTextureData(live); feed.Apply(false);
        }

        // The built-in, camera-free practice uses a synthetic jewel with a coloured face.
        void Practice()
        {
            var tone=(Tone)(demoIndex%4);
            Color32 c=Table.Swatch(tone);
            for(int y=0;y<Pigment.Side;y++) for(int x=0;x<Pigment.Side;x++)
            {
                int k=3*(y*Pigment.Side+x);
                float dx=(x-192)/169f,dy=(y-188)/160f;
                bool gem=Mathf.Abs(dx)<1 && Mathf.Abs(dy)<1 && Mathf.Abs(dx)+Mathf.Abs(dy)<1.43f;
                float light=Mathf.Abs(dx)+Mathf.Abs(dy)<.77f?.95f:dy<0?1.08f:dx>.3f?.76f:.58f;
                bool shine=Math.Abs(x-101)+Math.Abs(y-118)<18;
                live[k]=gem?(shine?(byte)255:(byte)Mathf.Min(c.r*light,255)):(byte)240;
                live[k+1]=gem?(shine?(byte)255:(byte)Mathf.Min(c.g*light,255)):(byte)226;
                live[k+2]=gem?(shine?(byte)255:(byte)Mathf.Min(c.b*light,255)):(byte)199;
            }
            feed.LoadRawTextureData(live); feed.Apply(false);
        }
        void Act(int key)
        {
            double now=Now;
            if(paused || link==null || !link.Connected || key==0) return;
            if(key==4 || (key==3 && (practice!=null?practice.Seat.Phase!=RoomSeat.Hunt:!link.Demo || round.Phase!=Stage.Hunt))){table.Place();return;}
            if(now-lastAction<.32) return;
            lastAction=now;
            var seat=practice?.Seat??link.Room;
            if(seat!=null && seat.State!=null && table.Sound!=null)
            {
                if(key==2 && Table.SoundButton(seat)){table.Sound.Toggle();return;}
                table.Sound.Press();
            }
            if(practice!=null)
            {
                if(key==2 && practice.Seat.Open){practice=null;Forget();}
                else practice.Act(key,now);
                return;
            }
            if(link.Room!=null)
            {
                link.Room.Act(key,now,live,frameAt);
                if(link.Room.Phase!=RoomSeat.Review) Forget();
                return;
            }
            round.Tick(now);
            switch(round.Phase)
            {
                case Stage.Ready:
                case Stage.Award:
                    if(link.Demo && key==2){practice=new Rival();return;}
                    if(key==1)
                    {
                        Forget(); round.Start(now);
                        demoIndex=(int)round.Target;
                    }
                    break;
                case Stage.Hunt:
                    if(key==2)
                    {
                        if(settle>=0) settle=-1;
                        else round.Pass("Offering passed",now);
                    }
                    if(key==3 && link.Demo){demoIndex++; Practice();}
                    if(key==1 && settle<0) {settle=now;previousFrame=frameAt;}
                    break;
                case Stage.Review:
                    if(key==1) round.Confirm(now);
                    if(key==2) {round.Retake(now); Forget();}
                    break;
            }
            Sync();
        }
        void Sync()
        {
            if(shown==round.Phase) return;
            shown=round.Phase;
            settle=-1;
            if(shown==Stage.Review)
            {
                feed.LoadRawTextureData(round.Still); feed.Apply(false);
                Array.Clear(live,0,live.Length);
            }
            if(shown==Stage.Inspect || shown==Stage.Award) Forget();
            if(shown==Stage.Hunt){Forget();if(link.Demo) Practice();}
            if(shown==Stage.Award) table.Pay(round.Points.Gold,round.Bank);
        }
        void Update()
        {
            if(paused || link==null) return;
            double now=Now;
            if(practice!=null)
            {
                practice.Tick(now);
                table.DrawRoom(practice.Seat,true,now,100);
            }
            else if(link.Room!=null)
            {
                var room=link.Room;
                if(room.State==null){table.Draw(round,link,now,100,-1);return;}
                bool connected=link.Connected && now-room.Updated<3;
                if(!connected){room.Cancel();Forget();}
                else if(frameAt>0 && room.Phase!=RoomSeat.Review &&
                    (room.Phase!=RoomSeat.Hunt || now-frameAt>Round.Fresh))Forget();
                table.DrawRoom(room,connected,now,now-frameAt);
            }
            else
            {
            round.Tick(now);
            if(!link.Connected && (round.Phase==Stage.Hunt || round.Phase==Stage.Review))
                round.Pass("Link closed",now);
            Sync();
            if(round.Phase==Stage.Hunt)
            {
                if(link.Demo) frameAt=now;
                if(settle>=0 && now-settle>=1)
                {
                    // Require a frame produced after arming. No action uses a frozen preview.
                    if(frameAt>previousFrame && frameAt>=settle && now-frameAt<=Round.Fresh)
                    {
                        round.Capture(live,frameAt,now); settle=-1;
                        lastAction=now;
                    }
                    else if(now-settle>2)
                    {
                        round.Capture(null,-100,now);
                        settle=-1;
                    }
                }
                if(now-frameAt>Round.Fresh && frameAt>0)
                {
                    frameAt=-100;
                    Array.Clear(live,0,live.Length);
                    feed.LoadRawTextureData(live); feed.Apply(false);
                }
            }
            Sync();
            table.Draw(round,link,now,now-frameAt,settle);
            }
            int action=0;
            var keyboard=Keyboard.current;
            if(keyboard!=null)
            {
                if(keyboard.spaceKey.wasPressedThisFrame || keyboard.enterKey.wasPressedThisFrame) action=1;
                if(keyboard.backspaceKey.wasPressedThisFrame || keyboard.xKey.wasPressedThisFrame) action=2;
                if(keyboard.cKey.wasPressedThisFrame) action=3;
                if(keyboard.rKey.wasPressedThisFrame) action=4;
            }
            table.ResetPointers();
#if UNITY_ANDROID && !UNITY_EDITOR
            for(int i=0;i<2;i++)
            {
                if(!PXR_HandTracking.GetAimState(i==0?HandType.HandLeft:HandType.HandRight,ref hands[i])
                    || (hands[i].aimStatus&HandAimStatus.AimRayValid)==0)
                {armed[i]=false;continue;}
                var pose=hands[i].aimRayPose;
                var root=table.Head.parent;
                var p=pose.Position.ToVector3();
                var d=pose.Orientation.ToQuat()*Vector3.forward;
                var ray=new Ray(root?root.TransformPoint(p):p,root?root.TransformDirection(d):d);
                int hit=table.Point(ray,i);
                bool pinch=(hands[i].aimStatus&HandAimStatus.AimIndexPinching)!=0;
                if(pinch && armed[i] && hit!=0) action=hit;
                armed[i]=!pinch;
            }
#else
            if(Mouse.current!=null)
            {
                int hit=table.Point(Camera.main.ScreenPointToRay(Mouse.current.position.ReadValue()),0);
                if(Mouse.current.leftButton.wasPressedThisFrame && hit!=0) action=hit;
            }
#endif
            if(action!=0) Act(action);
        }
        void OnApplicationPause(bool value)
        {
            paused=value;
            if(link==null) return;
            if(value)
            {
                link.Room?.Cancel();
                if(round.Phase==Stage.Hunt || round.Phase==Stage.Review) round.Pass("Hunt paused",Now);
                Forget(); Sync();
            }
#if UNITY_ANDROID && !UNITY_EDITOR
            else PXR_Manager.EnableVideoSeeThrough=true;
#endif
        }
        void OnDestroy()
        {
            link?.Dispose();
            if(feed){Forget();Destroy(feed);}
            table?.Dispose();
        }
    }
}
