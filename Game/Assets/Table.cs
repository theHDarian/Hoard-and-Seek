using System;
using UnityEngine;
using UnityEngine.UI;

namespace Hoard
{
    // A spatial appraisal stand. All layout measurements are in canvas units.
    public sealed class Table : IDisposable
    {
        public Transform Head {get;}
        readonly RectTransform board;
        readonly Font font;
        readonly Sprite panel;
        readonly Texture2D paper;
        readonly Color ink=C("14243A"), jade=C("123E44"), cream=C("FFF1CA"), gold=C("FFD064"), mint=C("88E1C5");
        readonly Text quote, phase, prompt, timer, hint, label, badge, balance, footer, caption, score;
        readonly Text[] buttons=new Text[3];
        readonly Image[] plates=new Image[3], dots=new Image[2];
        readonly RawImage elder, preview;
        readonly Image progress, medallion;
        readonly Image[] gems=new Image[4];
        readonly Transform[] coins=new Transform[12];
        readonly Material[] metals=new Material[3];
        readonly bool[] available=new bool[3];
        int visibleCoins;
        float payAt=-100;
        bool placed;
        static Color C(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c;}
        public static Color32 Swatch(Tone tone)
        {
            switch(tone)
            {
                case Tone.Red:return new Color32(232,46,46,255);
                case Tone.Green:return new Color32(46,162,77,255);
                case Tone.Blue:return new Color32(35,101,213,255);
                default:return new Color32(250,210,30,255);
            }
        }
        static RectTransform Rect(string name,Transform parent,float x,float y,float w,float h)
        {
            var r=(RectTransform)new GameObject(name,typeof(RectTransform)).transform;
            r.SetParent(parent,false);
            r.sizeDelta=new Vector2(w,h);
            r.anchoredPosition=new Vector2(x,y);
            return r;
        }
        Image Box(string name,float x,float y,float w,float h,Color color,bool rounded=true)
        {
            var img=Rect(name,board,x,y,w,h).gameObject.AddComponent<Image>();
            if(rounded){img.sprite=panel;img.type=Image.Type.Sliced;}
            img.raycastTarget=false;
            img.color=color;
            return img;
        }
        Image Jewel(float x,float y,float size,Color color)
        {
            var img=Box("Gem",x,y,size,size,color,false);
            img.rectTransform.localRotation=Quaternion.Euler(0,0,45);
            return img;
        }
        Text Words(string name,float x,float y,float w,float h,int size,Color color,
                   string value="",bool bold=false,TextAnchor anchor=TextAnchor.MiddleCenter)
        {
            var t=Rect(name,board,x,y,w,h).gameObject.AddComponent<Text>();
            t.font=font;
            t.fontSize=size; t.fontStyle=bold?FontStyle.Bold:FontStyle.Normal;
            t.alignment=anchor;
            t.color=color; t.text=value;
            t.resizeTextForBestFit=true;
            t.resizeTextMinSize=Mathf.Max(17,size-10);
            t.resizeTextMaxSize=size;
            t.raycastTarget=false;
            return t;
        }
        RawImage Picture(string name,float x,float y,float size,Texture tex)
        {
            var img=Rect(name,board,x,y,size,size).gameObject.AddComponent<RawImage>();
            img.texture=tex; img.raycastTarget=false;
            return img;
        }
        void Button(int i,float x,float w)
        {
            Box("Button lip",x,-365,w,100,i==0?C("AC632C"):ink);
            plates[i]=Box("Control",x,-357,w,98,i==0?gold:C("24515A"));
            buttons[i]=Words("Action",x,-357,w-20,78,37,i==0?ink:cream,"",true);
        }
        public Table(Camera eye,Font face,Texture2D art,Material coin,Texture2D video)
        {
            Head=eye.transform; font=face;
            board=Rect("Council table",null,0,0,1460,900);
            var canvas=board.gameObject.AddComponent<Canvas>();
            canvas.renderMode=RenderMode.WorldSpace;
            canvas.worldCamera=eye;
            board.localScale=Vector3.one*.0013f;
            // Nine-slice rounded rectangles shared across all panels.
            paper=new Texture2D(64,64,TextureFormat.RGBA32,false);
            for(int y=0;y<64;y++)for(int x=0;x<64;x++)
            {
                float u=Mathf.Max(0,Mathf.Abs(x-31.5f)-10),v=Mathf.Max(0,Mathf.Abs(y-31.5f)-10);
                paper.SetPixel(x,y,new Color(1,1,1,Mathf.Clamp01(21.7f-Mathf.Sqrt(u*u+v*v))));
            }
            paper.Apply();
            panel=Sprite.Create(paper,new Rect(0,0,64,64),new Vector2(.5f,.5f),100,0,
                SpriteMeshType.FullRect,new Vector4(24,24,24,24));
            Box("Shadow",0,-14,1444,875,C("341C27"));
            Box("Brass",0,0,1444,870,C("D39549"));
            Box("Inset",0,0,1430,856,ink);
            Jewel(-650,366,48,gold);Jewel(-650,366,28,C("DE6834"));Jewel(-650,372,10,cream);
            Words("Game",-426,367,360,77,47,cream,"Hoard & Seek",true,TextAnchor.MiddleLeft);
            phase=Words("Round",13,368,460,76,31,mint,"",true);
            Box("Wallet",500,368,350,79,C("283951"));
            Jewel(371,368,30,gold);Jewel(371,368,15,C("DF8A31"));
            balance=Words("Gold",520,368,250,62,36,gold,"",true);

            Box("Portrait border",-462,8,448,592,gold);
            Box("Portrait",-462,8,436,580,C("FFF5E4"));
            elder=Picture("The Treasure Hunter",-462,83,400,art);
            Box("Dialogue",-462,-202,436,160,C("194951"));
            Words("Elder",-462,-158,408,51,25,gold,"THE TREASURE HUNTER",true);
            quote=Words("Speech",-462,-222,400,90,31,Color.white);

            Box("Offering inset",234,8,906,592,jade);
            Box("Frame trim",32,32,443,443,C("86643F"));
            Box("Frame",32,32,436,436,ink);
            preview=Picture("Confirmed crop",32,32,416,video);
            preview.uvRect=new Rect(0,1,1,-1);
            for(int i=0;i<4;i++)
            {
                int a=(i%2==0?1:-1),b=i<2?1:-1;
                Box("Corner",32+a*190,32+b*211,49,8,gold,false);
                Box("Corner",32+a*211,32+b*190,8,49,gold,false);
            }
            medallion=Box("Seal",32,46,224,224,C("B9712E"));
            medallion.rectTransform.localRotation=Quaternion.Euler(0,0,45);
            score=Words("Reward",32,48,382,173,80,gold,"",true);
            caption=Words("Frame note",32,-96,377,83,29,cream,"",true);
            label=Words("Source",32,-235,431,63,24,mint,"",true);
            badge=Words("Category",466,235,386,49,26,gold,"",true);
            prompt=Words("Prompt",466,141,390,133,51,Color.white,"",true);
            for(int i=0;i<4;i++)gems[i]=Jewel(401+44*i,42,20,Swatch((Tone)i));
            Box("Time track",466,0,344,12,C("0D2D32"),false);
            progress=Box("Time remaining",466,0,344,12,gold,false);
            progress.rectTransform.pivot=new Vector2(0,.5f);
            progress.rectTransform.anchoredPosition=new Vector2(294,0);
            timer=Words("Timer",466,-68,384,92,55,cream,"",true);
            hint=Words("Instructions",466,-189,376,133,31,Color.white);
            footer=Words("Input",-466,-358,428,103,26,mint);
            Button(2,-88,260); Button(1,191,267); Button(0,515,342);
            for(int i=0;i<2;i++){dots[i]=Jewel(0,0,24,Color.white);dots[i].enabled=false;}
            for(int i=0;i<3;i++)
            {
                metals[i]=new Material(coin);
                metals[i].SetColor("_BaseColor",i==0?C("CA7925"):i==1?gold:cream);
            }
            for(int i=0;i<coins.Length;i++)
            {
                var token=new GameObject("Gold ducat").transform;
                token.SetParent(board,false);
                for(int j=0;j<3;j++)
                {
                    var g=GameObject.CreatePrimitive(j==2?PrimitiveType.Cube:PrimitiveType.Cylinder);
                    UnityEngine.Object.Destroy(g.GetComponent<Collider>());
                    g.transform.SetParent(token,false);
                    g.transform.localPosition=new Vector3(0,j==0?0:j==1?4:7,0);
                    g.transform.localScale=j==0?new Vector3(68,5,68):j==1?new Vector3(58,2,58):new Vector3(22,2,22);
                    g.transform.localRotation=Quaternion.Euler(0,45,0);
                    g.GetComponent<Renderer>().sharedMaterial=metals[j];
                }
                coins[i]=token;
                token.gameObject.SetActive(false);
            }
        }

        public void Place()
        {
            if(!Head) return;
            board.rotation=Quaternion.Euler(0,Head.eulerAngles.y,0);
            board.position=Head.position+board.forward*1.56f-Vector3.up*.045f;
            placed=true;
        }
        public void Pay(int amount,int total)
        {
            if(amount==0)return;
            payAt=Time.unscaledTime;
            visibleCoins=Mathf.Min(12,1+total/15);
        }
        void Pile()
        {
            for(int i=0;i<visibleCoins;i++)
            {
                float t=Mathf.Clamp01((Time.unscaledTime-payAt-i*.053f)*1.6f);
                coins[i].gameObject.SetActive(t>0);
                float y=-280+(i/3)*13+510*(1-t*t)+Mathf.Abs(Mathf.Sin(t*4*Mathf.PI))*(1-t)*25;
                coins[i].localPosition=new Vector3(-686+(i%3)*60,y,-48);
                coins[i].localRotation=Quaternion.Euler(-28+360*(1-t),i*25,0);
            }
        }
        public void ResetPointers()
        {
            foreach(var dot in dots)dot.enabled=false;
            for(int i=0;i<3;i++)plates[i].color=available[i]?(i==0?gold:C("24515A")):C("3B5061");
        }
        public int Point(Ray ray,int index)
        {
            if(!new Plane(board.forward,board.position).Raycast(ray,out float distance))return 0;
            var v=board.InverseTransformPoint(ray.GetPoint(distance));
            if(Mathf.Abs(v.x)>723 || Mathf.Abs(v.y)>436)return 0;
            dots[index].enabled=true;
            dots[index].rectTransform.anchoredPosition=new Vector2(v.x,v.y);
            for(int i=0;i<3;i++)
            {
                var rect=plates[i].rectTransform;
                if(!available[i] || Mathf.Abs(v.x-rect.anchoredPosition.x)>rect.sizeDelta.x*.5f ||
                    Mathf.Abs(v.y-rect.anchoredPosition.y)>60)continue;
                plates[i].color=i==0?cream:C("348175");
                return i+1;
            }
            return 0;
        }

        public void Draw(Round r,OfferingLink link,double now,double age,double hold)
        {
            if(!placed || Time.timeSinceLevelLoad<1.25f) Place();
            bool hunt=r.Phase==Stage.Hunt,review=r.Phase==Stage.Review, result=r.Phase==Stage.Award;
            bool examining=r.Phase==Stage.Inspect, ready=r.Phase==Stage.Ready;
            bool pass=r.PassReason!=null;
            bool armed=hold>=0;
            bool good=result && r.Points.Gold>0;
            bool live=hunt && age<=Round.Fresh;
            string tone=r.Target.ToString().ToUpperInvariant();
            float wobble=Mathf.Sin(Time.unscaledTime*2.8f);
            int pose=review||examining?1:good?2:0;
            elder.uvRect=new Rect(pose/3f,0,1f/3f,1);
            elder.rectTransform.anchoredPosition=new Vector2(-462,82+4*wobble);
            elder.rectTransform.localRotation=Quaternion.Euler(0,0,wobble*(good?2:.6f));
            phase.text=ready?"SOLO   /   APPRAISAL":"APPRAISAL   /   "+r.Number.ToString("00");
            balance.text=r.Bank+" GOLD";
            preview.enabled=live||review;
            medallion.enabled=ready||result||examining;
            medallion.color=good?C("A35A21"):C("28575C");
            score.text=ready?"30s":examining?"...":result?(pass?"-":"+"+r.Points.Gold):"";
            caption.text=ready?"PER HUNT":examining?"APPRAISING":result?(pass?"PASSED":"GOLD"):!live&&!review?"Waiting for image":"";
            label.text=link.Demo?"PRACTICE  /  SAMPLE GEM":link.Fixture?"TEST  /  SYNTHETIC":review?"PC  /  FROZEN CROP":live?"PS3 EYE  /  LIVE":"PC BRIDGE  /  LOCAL";
            badge.text=ready?"THE FIRST TRIAL":result?"THE VERDICT":review?"YOUR OFFERING":examining?"UNDER THE LENS":"BRING ME";
            prompt.text=ready?"A colour\nhunt":pass?r.PassReason:result?(r.Points.Match==80?"Strong match":r.Points.Match>0?"Partial match":"No match"):"Something\n"+tone;
            for(int i=0;i<4;i++)
            {
                gems[i].enabled=ready || (!pass && i==(int)r.Target);
                gems[i].rectTransform.anchoredPosition=new Vector2(ready?401+i*44:466,42);
            }
            progress.rectTransform.sizeDelta=new Vector2((float)(result||ready?344:344*r.Remaining(now)/Round.Limit),12);
            progress.color=hunt && r.Remaining(now)<6?C("FF9979"):gold;
            timer.text=ready?"80 + 20":hunt?Math.Ceiling(r.Remaining(now))+"s":review?"Confirm   "+Math.Ceiling(Round.ReviewSeconds-now+r.Changed)+"s":
                examining?"One look...":pass?"0 GOLD":r.Percent+"% "+tone;
            hint.text=ready?"Match the colour for 80.\nEarn up to 20 for speed.\nStay within easy reach.":
                review?"Only this square counts.\nRetaking uses the\noriginal hunt timer.":
                examining?"Checking the colours\non this device.":
                result?(pass?"Ready when you are.":"Match  +"+r.Points.Match+"     Speed  +"+r.Points.Speed+"\nCentre counts more.\n12% partial, 42% strong."):
                armed?"Hold still for the lens.":r.Notice??(live?"Fill the square with\nyour treasure.\nHold still for 1 second.":"Check the camera.\nYou can pass this round.");
            quote.text=ready?"What treasures lie\nwithin your reach?":hunt?"Find me a flash of "+tone.ToLowerInvariant()+"!":
                review?"Shall I take a closer look?":examining?"By my golden glass...":pass?"Every hunter needs a rest.":
                r.Points.Match==80?"Magnificent! A prize\nfor the royal vault!":good?"A glimmer of "+tone.ToLowerInvariant()+"!\nWorth a few coins.":"My lens found too little\n"+tone.ToLowerInvariant()+". Try another!";
            footer.text=link.Demo?"Practice gem only\nAim and pinch a button":link.Connected?"Aim and pinch or use PC\nNothing is uploaded":link.Error==null?"Connecting to PC...":"PC link closed\nRelaunch from the PC";
            buttons[0].text=ready?"Start hunt":hunt?(armed?"Hold still...":"Capture"):review?"Offer it":examining?"Judging...":"Play again";
            buttons[1].text=review?"Retake":hunt?(armed?"Cancel":"Pass"):"-";
            buttons[2].text=hunt && link.Demo?"Swap gem":"Centre";
            available[0]=link.Connected && !examining && (!hunt || live && !armed);
            available[1]=hunt||review;
            available[2]=true;
            for(int i=0;i<3;i++)buttons[i].color=available[i]?(i==0?ink:cream):C("ABBAC5");
            Pile();
        }
        int ceremony=-1;
        float poseAt;
        public void DrawRoom(RoomSeat r,bool connected,double now,double age)
        {
            if(!placed || Time.timeSinceLevelLoad<1.25f)Place();
            var s=r.State;
            bool hunt=r.Phase==RoomSeat.Hunt, review=r.Phase==RoomSeat.Review;
            bool reveal=r.Phase==RoomSeat.Reveal, award=r.Phase==RoomSeat.Award;
            bool brief=r.Phase==RoomSeat.Brief, waiting=r.Phase==RoomSeat.Waiting;
            bool checking=r.Phase==RoomSeat.Checking, locked=r.Phase==RoomSeat.Sealed;
            bool live=hunt && age<=Round.Fresh;
            int focus=reveal?r.Revealing:-1;
            if(focus!=ceremony){ceremony=focus;poseAt=Time.unscaledTime;}
            var item=reveal?s.players[focus].offering:award?r.Me.offering:null;
            float t=Time.unscaledTime-poseAt;
            bool inspect=review||checking||(reveal&&t<.55f);
            bool good=item!=null&&item.gold>0;
            float bounce=reveal?Mathf.Sin(Mathf.Clamp01(t/.85f)*Mathf.PI):0;
            int pose=inspect?1:good?2:0;
            elder.uvRect=new Rect(pose/3f,0,1f/3f,1);
            elder.rectTransform.anchoredPosition=new Vector2(-462+12*bounce,82+4*Mathf.Sin(Time.unscaledTime*2.8f)-9*bounce);
            elder.rectTransform.localRotation=Quaternion.Euler(0,0,-4*bounce);
            phase.text="DUEL   /   "+(s.seat==0?"EMBER":"JUNIPER")+"   /   "+s.round;
            balance.text=r.Me.bank+" GOLD";
            preview.enabled=connected&&(live||review);
            medallion.enabled=!preview.enabled;
            medallion.color=good?C("A35A21"):C("28575C");
            string seconds=Math.Ceiling(r.Left(now))+"s";
            score.text=preview.enabled?"":!connected?"!":item!=null?"+"+item.gold:
                brief?seconds:hunt?"...":locked?"?":checking?"...":"30s";
            caption.text=preview.enabled?"":!connected?"LINK CLOSED":item!=null?item.status:
                brief?"GET READY":hunt?"WAITING FOR IMAGE":locked?"SEALED":checking?"APPRAISING":"PER HUNT";
            label.text=item!=null?(item.label??"").ToUpperInvariant():hunt||review?
                (s.sample?"SAMPLE  /  LOCAL QWEN":review?"PC  /  FROZEN CROP":"PS3 EYE  /  LOCAL"):
                "ROOM   "+s.code;
            badge.text=award?"THE HOARDS":reveal?"THE REVEAL":brief||hunt||review?"BRING ME":"DRAGON COUNCIL";
            prompt.text=!connected?"Link lost":award?r.Me.bank==r.Friend.bank?"A tie!":r.Me.bank>r.Friend.bank?"You lead!":"They lead!":
                reveal?focus==0?"Ember":"Juniper":hunt||review||brief?s.prompt.ToUpperInvariant():
                checking?"One look...":locked?"Sealed":waiting?"Ready!":"Two dragons";
            for(int i=0;i<4;i++){
                gems[i].enabled=s.round==0 || ((Tone)i).ToString()==s.prompt;
                gems[i].rectTransform.anchoredPosition=new Vector2(s.round==0?401+i*44:466,42);
            }
            progress.rectTransform.sizeDelta=new Vector2((float)(hunt||review||locked?344*r.Left(now)/30:344),12);
            progress.color=(hunt||review)&&r.Left(now)<6?C("FF9979"):gold;
            timer.text=award?"You "+r.Me.bank:reveal?"+"+(item?.gold??0):hunt||review||brief||locked?seconds:
                checking?"...":r.Friend.ready?"Both here":r.Friend.joined?"Joined":"1 of 2";
            hint.text=!connected?"Reconnect from the PC.":award?"Friend  "+r.Friend.bank+" gold\nReady for another?":
                reveal && item!=null?"Match  "+item.match+"\nSpeed  "+item.speed:
                review?"Send this square to the\nPC judge? The timer runs.":
                hunt?r.Warning??(string.IsNullOrEmpty(s.notice)?"Centre a safe object.\nStay within reach.":s.notice):
                checking?"Checking your offering.":locked?"Waiting for the reveal.":
                brief?"Stay within easy reach.":"Ready up in both seats.";
            quote.text=inspect?"Let me see that treasure.":reveal?good?"A prize for the hoard!":"A valiant offering.":
                award?"Count your coins!":locked?"My lips are sealed.":hunt?"Bring me a flash of "+s.prompt.ToLowerInvariant()+"!":"Two hoards, one hunt!";
            footer.text="Private PC judge\nOnly labels are shared";
            buttons[0].text=r.Open?award?"Next round":"Ready up":hunt?"Capture":review?"Offer it":"Wait";
            buttons[1].text=review?"Retake":hunt?"Pass":"-";
            buttons[2].text="Centre";
            available[0]=connected&&(r.Open||review||live);
            available[1]=connected&&(hunt||review);
            available[2]=true;
            for(int i=0;i<3;i++)buttons[i].color=available[i]?(i==0?ink:cream):C("ABBAC5");
            Pile();
        }

        public void Dispose()
        {
            UnityEngine.Object.Destroy(board.gameObject);
            UnityEngine.Object.Destroy(panel);
            UnityEngine.Object.Destroy(paper);
            foreach(var m in metals)UnityEngine.Object.Destroy(m);
        }
    }
}
