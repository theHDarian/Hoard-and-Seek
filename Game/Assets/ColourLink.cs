using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading.Tasks;
using UnityEngine;

namespace Hoard
{
    // One request in flight. Only a Confirm can return pixels to the PC judge.
    public sealed class ColourLink : IDisposable
    {
        readonly ColourRound round;
        readonly Action recenter;
        readonly FindCutout find;
        readonly byte[] pixels=new byte[Pigment.Bytes];
        public readonly Texture2D Feed;
        public bool Online {get;private set;}
        public bool Failed {get;private set;}
        double frame=-100;
        TcpListener listener;
        TcpClient client;
        static readonly string[] Tones={"other","red","blue","green","yellow","white","grey","black",
                                         "brown","orange","pink","purple","beige","teal","clear"};
        static double Now=>Time.realtimeSinceStartupAsDouble;
        public bool Fresh=>frame>=0 && Now-frame<=Round.Fresh;

        public static int TinyKnight()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            using var unity=new AndroidJavaClass("com.unity3d.player.UnityPlayer");
            using var activity=unity.GetStatic<AndroidJavaObject>("currentActivity");
            using var intent=activity.Call<AndroidJavaObject>("getIntent");
            return intent.Call<int>("getIntExtra","tinyKnight",0);
#else
            return 0;
#endif
        }

        public ColourLink(ColourRound run,Action place,FindCutout cutouts)
        {
            round=run;recenter=place;find=cutouts;
            Feed=new Texture2D(384,384,TextureFormat.RGB24,false){wrapMode=TextureWrapMode.Clamp};
#if UNITY_ANDROID && !UNITY_EDITOR
            using var unity=new AndroidJavaClass("com.unity3d.player.UnityPlayer");
            using var activity=unity.GetStatic<AndroidJavaObject>("currentActivity");
            using var intent=activity.Call<AndroidJavaObject>("getIntent");
            var tag=intent.Call<string>("getStringExtra","hoardLink");
            if(!string.IsNullOrEmpty(tag))Listen(tag);
#endif
        }
        void Upload(){Feed.LoadRawTextureData(pixels);Feed.Apply(false);}
        void Forget()
        {
            if(frame<0)return;
            frame=-100;
            Array.Clear(pixels,0,pixels.Length);
            if(Feed)Upload();
        }
        public void Expire()
        {
            if(round.Phase!=Visit.Review && (round.Phase!=Visit.Frame || !Fresh))Forget();
        }
        static async Task Read(NetworkStream s,byte[] data)
        {
            for(int at=0;at<data.Length;)
            {
                int n=await s.ReadAsync(data,at,data.Length-at);
                if(n==0)throw new EndOfStreamException();
                at+=n;
            }
        }
        async void Listen(string tag)
        {
            byte[] scratch=new byte[Pigment.Bytes];
            try
            {
                listener=new TcpListener(IPAddress.Loopback,38493);
                listener.Start(1);
                client=await listener.AcceptTcpClientAsync();
                client.NoDelay=true;
                using var stream=client.GetStream();
                byte[] hello=System.Text.Encoding.ASCII.GetBytes((round.Royal?"REIGN1 ":round.Stories?"TALE1 ":round.Defence?"PIP1 ":round.Knight?"QUEST ":"GOLD4 ")+tag+"\n");
                await stream.WriteAsync(hello,0,hello.Length);
                byte[] h=new byte[10], reply=new byte[round.Royal?35:round.Stories?28:round.Defence?27:19];
                while(listener!=null)
                {
                    await Read(stream,h);
                    double stamp=Now-(h[3]+256*h[4])*.001;
                    if(h[2]>=3)
                    {
                        int count=h[3]+256*h[4],turn=h[7]+256*h[8];
                        bool ruling=h[2]==5 && (round.Stories || round.Royal);
                        if(!round.Defence || (!ruling && (h[2]>4 || h[5]>1)) || count<1 || count>384)
                            throw new InvalidDataException();
                        var body=new byte[count];
                        await Read(stream,body);
                        string text=new System.Text.UTF8Encoding(false,true).GetString(body);
                        foreach(char c in text)if(char.IsControl(c))throw new InvalidDataException();
                        if(ruling)
                        {
                            if((round.Request&65535)==turn)
                            {
                                if(round.Royal)round.Examine(round.Request,h[5],h[6],Now);
                                else round.Interpret(round.Request,(ColourResult)h[5],h[6],text,Now);
                            }
                        }
                        else if(h[2]==4 && h[1]==(int)Visit.Question)round.Present(turn,h[5],text,Now);
                        else if(h[2]==3)round.Dialogue(turn,h[5],(Visit)h[1],text,h[6],h[9],Now);
                        Array.Clear(h,0,h.Length);
                    }
                    if(h[5]==0 && h[9]!=0)throw new InvalidDataException();
                    // A portrait is an optional, separate message. Never delay
                    // the clock or a judgement waiting for segmentation.
                    if(h[2]==2)
                    {
                        if(h[5]!=0)throw new InvalidDataException();
                        var rgba=new byte[Pigment.Side*Pigment.Side*4];
                        try
                        {
                            await Read(stream,rgba);
                            if(listener!=null && (round.Request&65535)==h[7]+256*h[8] &&
                               (round.Phase==Visit.Inspect ||
                                (round.Phase==Visit.Wait || round.Phase==Visit.Reunion) && round.Submitted))
                                find.SetOffering(rgba);
                        }
                        finally{Array.Clear(rgba,0,rgba.Length);}
                    }
                    if(h[2]==1)
                    {
                        await Read(stream,scratch);
                        if(round.Phase==Visit.Frame && stamp>=round.Entered && Now-stamp<=Round.Fresh)
                        {
                            Buffer.BlockCopy(scratch,0,pixels,0,pixels.Length);
                            frame=stamp; Upload();
                        }
                        Array.Clear(scratch,0,scratch.Length);
                    }
                    Online=true;
                    var prior=round.Phase;
                    if(h[5]!=0 && (round.Request&65535)==h[7]+256*h[8])
                    {
                        if(round.Stories || round.Royal)throw new InvalidDataException();
                        if(round.Knight)
                            round.ObserveShield(round.Request,h[5]==1 && h[9]==0?(ShieldUse)h[6]:(ShieldUse)255,Now);
                        else round.Observe(round.Request,(ColourResult)h[5],Tones[h[6]<Tones.Length?h[6]:0],Now,(ColourResult)h[9]);
                    }
                    if(h[0]==4)recenter();
                    else if(h[0]!=0 && h[1]==(int)prior && prior==round.Phase)
                        round.Act(h[0],Now,pixels,frame);
                    bool submit=prior==Visit.Review && round.Phase==Visit.Inspect;
                    if(submit)Buffer.BlockCopy(pixels,0,scratch,0,pixels.Length);
                    Expire();
                    reply[0]=(byte)round.Phase; reply[1]=(byte)round.Prompt;
                    reply[2]=(byte)Math.Ceiling(round.Left(Now));
                    reply[3]=(byte)round.Request; reply[4]=(byte)(round.Request>>8);
                    reply[5]=(byte)(submit?1:0);
                    reply[6]=(byte)round.Bank; reply[7]=(byte)(round.Bank>>8);
                    reply[8]=(byte)round.OtherBank; reply[9]=(byte)(round.OtherBank>>8);
                    bool reveal=round.Phase==Visit.Result;
                    reply[10]=reveal?(byte)(round.Mine.Gold+round.Bonus):(byte)0;
                    reply[11]=reveal?(byte)(round.Friend.Gold+round.OtherBonus):(byte)0;
                    reply[12]=reveal?(byte)round.Outcome:(byte)0;
                    reply[13]=(byte)(round.Notice!=null?1:0);
                    reply[14]=(byte)(find.HasOffering?1:0);
                    // Result-only attribute points for the panel. Never leak the other seat during play.
                    bool pair=reveal && round.Paired;
                    reply[15]=pair && round.Submitted?Score.Attribute(round.MyColour):(byte)0;
                    reply[16]=pair && round.Submitted?Score.Attribute(round.MyShape):(byte)0;
                    reply[17]=pair?Score.Attribute(round.FriendColour):(byte)0;
                    reply[18]=pair?Score.Attribute(round.FriendShape):(byte)0;
                    if(round.Defence)
                    {
                        if(round.Stories || round.Royal)reply[27]=(byte)round.PropIndex;
                        if(round.Royal)
                        {
                            reply[28]=(byte)(round.Winner+1);
                            for(int i=0;i<2;i++)
                            {
                                bool publicSeat=round.Hearing && i<=round.Speaker ||
                                    round.Phase==Visit.Deliberation || round.Chosen;
                                reply[29+i]=publicSeat?(byte)round.Seals(i):(byte)0;
                                reply[31+i]=publicSeat?(byte)round.Craft(i):(byte)0;
                                reply[33+i]=publicSeat?(byte)round.Case(i):(byte)0;
                            }
                        }
                        reply[19]=(byte)round.Number;reply[20]=(byte)(round.Number>>8);
                        reply[21]=(byte)round.Speaker;
                        reply[22]=(byte)(round.Words==null?0:1);
                        reply[23]=(byte)round.Bonus;reply[24]=(byte)round.OtherBonus;
                        reply[25]=round.Hearing?(byte)round.Mine.Gold:(byte)0;
                        reply[26]=round.Hearing?(byte)round.Friend.Gold:(byte)0;
                    }
                    await stream.WriteAsync(reply,0,reply.Length);
                    if(submit)
                    {
                        await stream.WriteAsync(scratch,0,scratch.Length);
                        Array.Clear(scratch,0,scratch.Length);
                    }
                }
            }
            catch(Exception){Failed=listener!=null;}
            finally
            {
                Array.Clear(scratch,0,scratch.Length);
                Close();
            }
        }
        void Close()
        {
            Online=false;Forget();find.ClearOffering();
            var server=listener;listener=null;
            client?.Close();server?.Stop();
        }
        public void Dispose(){Close();UnityEngine.Object.Destroy(Feed);}
    }
}
