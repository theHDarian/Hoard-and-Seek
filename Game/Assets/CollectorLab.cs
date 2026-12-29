using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using UnityEngine;

namespace Hoard
{
    // A read-only tabletop companion. The reviewed picture lives on the PC.
    public sealed class CollectorLab : Gathering
    {
        public bool council;
        static readonly string[] Guests={"knight","fairy","mouse","frog","ant","hamster",
            "snail","ladybird","goblin","ember","pirate","keeper",
            "knight","goblin","fairy","mug","crown","rod"};
        static readonly string[] Titles={"Knight's shield","Fairy's wand","Mouse's boat",
            "Frog's crown","Ants' bridge","Hamster's bed",
            "Snail's house","Ladybird's parasol","Goblin's music","Dragon's trophy",
            "Pirate's telescope","Magic door key",
            "Stop the army","Wake the volcano","Charm the moon",
            "Feast vessel","Royal crown","Court wand"};
        Transform sovereignHead;
        int Limit=>council?Guests.Length:6;
        TcpListener server;
        TcpClient client;
        int guest,phase=-1,score=255;
        string line="Open the judging lab on PC";
        float changed;
        bool connected;

        void Start()
        {
            SetUp("collector");
            cast.Load("Visitors");
            friendShadow.enabled=true;
            if(council)
            {
                cast.Load("Court");
                sovereignHead=cast.Joint("sovereign","head");
                line="Open the Council Lab on PC";
            }
#if UNITY_ANDROID && !UNITY_EDITOR
            using var unity=new AndroidJavaClass("com.unity3d.player.UnityPlayer");
            using var activity=unity.GetStatic<AndroidJavaObject>("currentActivity");
            using var intent=activity.Call<AndroidJavaObject>("getIntent");
            var tag=intent.Call<string>("getStringExtra","hoardLink");
            if(!string.IsNullOrEmpty(tag))Listen(tag);
#endif
        }

        static async System.Threading.Tasks.Task Read(NetworkStream stream,byte[] data,int size)
        {
            for(int i=0;i<size;)
            {
                int n=await stream.ReadAsync(data,i,size-i);
                if(n==0)throw new EndOfStreamException();
                i+=n;
            }
        }

        async void Listen(string tag)
        {
            try
            {
                server=new TcpListener(IPAddress.Loopback,council?38495:38494);
                server.Start(1);
                client=await server.AcceptTcpClientAsync();
                client.NoDelay=true;
                using var stream=client.GetStream();
                var hello=Encoding.ASCII.GetBytes((council?"COURT ":"BOOK1 ")+tag+"\n");
                await stream.WriteAsync(hello,0,hello.Length);
                var header=new byte[4];
                var words=new byte[90];
                while(server!=null)
                {
                    await Read(stream,header,4);
                    int index=header[0],mode=header[1],mark=header[2],count=header[3];
                    if(index>=Limit || mode>(council?7:6) || count<1 || count>words.Length ||
                       (mark!=255 && (mark>80 || !council && mark%40!=0)))throw new InvalidDataException();
                    await Read(stream,words,count);
                    if(server==null)return;
                    string caption=Encoding.UTF8.GetString(words,0,count);
                    if(caption.Contains("<"))throw new InvalidDataException();
                    if(!connected || guest!=index || phase!=mode || line!=caption)
                    {
                        changed=life;
                        if(connected && (guest!=index || mode==4 && phase!=4))magic.PlayOneShot(twinkle,.23f);
                    }
                    connected=true;
                    guest=index;phase=mode;score=mark;line=caption;
                    await stream.WriteAsync(header,0,4);
                }
            }
            catch(Exception){line="Reconnect the lab on PC";}
            finally{Close();}
        }

        void Update()
        {
            float dt=Time.unscaledDeltaTime;
            if(!placed)
            {
                settling+=Mathf.Min(dt,.05f);
                if(settling<.45f)return;
                Place();
            }
            life+=dt;
            float beat=life-changed;
            bool judged=connected && phase==4 && score!=255;
            cast.Begin(true);
            bool royal=council && guest>=12;
            if(guest!=9)cast.Hide("ember");
            string act=phase==3?"inspect":judged && beat<1.8f?(score>0?"approve":"puzzle"):"idle";
            float left=council?-.885f:ElderX;
            float right=council?.861f:FriendX;
            elderShadow.transform.localPosition=new Vector3(left,.01f,0);
            friendShadow.transform.localPosition=new Vector3(right,.01f,0);
            if(council)cast.Hide(royal?"collector":"sovereign");
            cast.Play(royal?"sovereign":"collector",act,life,left,0,0,council?.386f:.417f,24);
            var face=royal?sovereignHead:elderHead;
            face.localRotation*=Quaternion.Euler(8,0,0);
            cast.Play("juniper",judged && score==80 && beat<1.65f?"joy":"hope",
                judged?beat:life,right,0,0,.333f,-26,true);
            friendHead.localRotation*=Quaternion.Euler(10,0,0);
            float surface=head.position.y-transform.position.y-.68f;
            float bounce=Mathf.Sin(life*3);
            float lift=Ease(beat/.36f);
            float y=surface+.02f*bounce;
            cast.Prop("dais",0,y,.46f,council?.232f:.29f,council?0:life*8);
            float tilt=Mathf.Sin(life*1.55f);
            if(guest==9)
            {
                cast.Play("ember",judged && score>0?"joy":"proud",beat,0,y,.46f,.14f*lift,12*tilt,true);
            }
            else if(guest==4)
            {
                for(int i=-1;i<=1;i++)
                {
                    float hop=Mathf.Abs(Mathf.Sin(life*5+i));
                    cast.Prop("ant",i*.176f,y+.022f*hop,.48f,.224f*lift,10+13*tilt,0,5*hop);
                }
            }
            else
            {
                float rise=guest==1 || guest==7 || guest==14?.09f+.055f*bounce:guest==3?.072f*Mathf.Max(0,tilt):0;
                float size=guest==1 || guest==17?.351f:.416f;
                cast.Prop(Guests[guest],0,y+rise,.46f,size*lift,18*tilt,0,4*bounce);
            }
            for(int i=0;i<8;i++)
            {
                float a=i*2.4f+life;
                float p=Mathf.Repeat(life*.51f+i*.37f,1);
                cast.Prop("glint",.32f*Mathf.Cos(a),y+.51f*p,.44f+.23f*Mathf.Sin(a),
                    (.046f+.045f*(1-lift))*Mathf.Sin(p*Mathf.PI),0,0,a*51);
            }
            cast.End();
            string cue=phase==4?(judged?$"{score} / 80   match":"Another look"):"The Collector's lab";
            if(council)
            {
                if(phase==7)cue="Ember's Defence";
                else if(phase!=4)cue=royal?"The Sovereign":"The Collector";
            }
            card.Line(council?Titles[guest]:Titles[guest]+"   "+(guest+1)+" / 6",line,cue);
        }

        void Close()
        {
            connected=false;phase=-1;
            var prior=server;server=null;
            client?.Close();prior?.Stop();
        }
        void OnApplicationPause(bool pause){if(!pause)SeeThrough();}
        protected override void OnDestroy(){Close();base.OnDestroy();}
    }
}
