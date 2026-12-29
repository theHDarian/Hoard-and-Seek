using UnityEngine;
using UnityEngine.UI;

namespace Hoard
{
    // One piece of lettering. Fixed for dialogue, then tucked above the sightline.
    public sealed class ErrandCard : System.IDisposable
    {
        readonly Transform eye;
        readonly RectTransform sheet,words,hunt,button;
        RectTransform ledger;
        Text seat,colourMark,shapeMark,remark,award;
        readonly Texture2D paper;
        readonly Sprite tile;
        readonly Font face;
        readonly Text message,speaker,action,clock,request,hint;
        RectTransform view;
        RawImage preview;
        Text description;
        readonly Image sand;
        readonly Color deep=Colour("13273D"),cream=Colour("FFF2CC"),gold=Colour("FFD16B"),
                       sea=Colour("74E2C7"),brass=Colour("C58843");
        Quaternion home,following;
        Vector3 centre,followingCentre;
        int second=-1;
        static Color Colour(string code){ColorUtility.TryParseHtmlString("#"+code,out var c);return c;}
        static RectTransform Rect(Transform parent,string name,float x,float y,float width,float height)
        {
            var r=(RectTransform)new GameObject(name,typeof(RectTransform)).transform;
            r.SetParent(parent,false);
            r.sizeDelta=new Vector2(width,height);
            r.anchoredPosition=new Vector2(x,y);
            return r;
        }
        Image Panel(Transform parent,float x,float y,float w,float h,Color c,bool round=true)
        {
            var image=Rect(parent,"Inlay",x,y,w,h).gameObject.AddComponent<Image>();
            image.raycastTarget=false;
            if(round){image.sprite=tile;image.type=Image.Type.Sliced;}
            image.color=c;
            return image;
        }
        Text Type(Transform parent,string label,float x,float y,int width,int height,int size,Color c)
        {
            var text=Rect(parent,label,x,y,width,height).gameObject.AddComponent<Text>();
            text.raycastTarget=false;text.font=face;text.fontSize=size;
            text.text=label;text.color=c;text.alignment=TextAnchor.MiddleCenter;
            text.resizeTextForBestFit=true;text.resizeTextMinSize=22;text.resizeTextMaxSize=size;
            return text;
        }
        void Diamond(Transform parent,float x,float y,float size,Color c)
        {
            Panel(parent,x,y,size,size,c,false).rectTransform.localRotation=Quaternion.Euler(0,0,45);
        }
        void Frame(Transform parent,int w,int h)
        {
            Panel(parent,0,-6,w+4,h+3,Colour("492945"));
            Panel(parent,0,0,w,h,brass);
            Panel(parent,0,2,w-4,h-6,gold);
            Panel(parent,0,1,w-12,h-13,deep);
            foreach(int s in new[]{-1,1})
            {
                Diamond(parent,s*(w/2-7),0,20,brass);
                Diamond(parent,s*(w/2-7),0,12,gold);
            }
        }
        public ErrandCard(Camera camera)
        {
            eye=camera.transform;
            face=Resources.Load<Font>("BreeSerif-Regular");
            paper=new Texture2D(64,64,TextureFormat.RGBA32,false);
            for(int y=0;y<64;y++)for(int x=0;x<64;x++)
            {
                float u=Mathf.Max(0,Mathf.Abs(x-31.5f)-6),v=Mathf.Max(0,Mathf.Abs(y-31.5f)-6);
                paper.SetPixel(x,y,new Color(1,1,1,Mathf.Clamp01(25.8f-Mathf.Sqrt(u*u+v*v))));
            }
            paper.Apply(false,true);
            tile=Sprite.Create(paper,new Rect(0,0,64,64),Vector2.one*.5f,100,0,
                               SpriteMeshType.FullRect,new Vector4(31,31,31,31));
            sheet=Rect(null,"Collector's request",0,0,1060,300);
            sheet.localScale=Vector3.one*.00142f;
            var canvas=sheet.gameObject.AddComponent<Canvas>();
            canvas.renderMode=RenderMode.WorldSpace;
            canvas.worldCamera=camera;
            words=Rect(sheet,"Speech",0,0,990,164);
            Frame(words,990,164);
            speaker=Type(words,"The Collector",0,39,570,56,38,sea);
            for(int s=-1;s<=1;s+=2)
            {
                Panel(words,s*302,38,211,3,brass,false);
                Diamond(words,s*180,38,10,gold);
            }
            message=Type(words,"Hoard & Seek",0,-18,932,90,59,cream);
            button=Rect(words,"Cue",0,-100,480,75);
            Panel(button,0,-6,501,76,brass);
            Panel(button,0,0,501,76,gold);
            action=Type(button,"Begin",0,1,475,62,39,deep);
            hunt=Rect(sheet,"Shield hunt",0,0,694,146);
            Frame(hunt,694,146);
            request=Type(hunt,"A tiny knight's shield",-68,23,492,66,45,cream);
            hint=Type(hunt,"Found it?  Pinch or press Space",-68,-28,487,49,30,sea);
            Panel(hunt,192,0,3,89,brass,false);
            clock=Type(hunt,"30s",258,3,125,97,57,gold);
            Panel(hunt,0,-62,606,6,Colour("4B4C5E"),false);
            sand=Panel(hunt,0,-62,606,6,sea,false);
            sand.rectTransform.pivot=new Vector2(0,.5f);
            sand.rectTransform.anchoredPosition=new Vector2(-303,-62);
            sheet.gameObject.SetActive(false);
        }
        public void Place()
        {
            home=following=Quaternion.Euler(0,eye.eulerAngles.y,0);
            centre=followingCentre=eye.position;
            sheet.SetPositionAndRotation(centre+home*new Vector3(0,.414f,1.73f),home);
            sheet.gameObject.SetActive(true);
        }
        public void Line(string name,string line,string cue=null)
        {
            if(ledger)ledger.gameObject.SetActive(false);
            hunt.gameObject.SetActive(false);
            words.gameObject.SetActive(true);
            button.gameObject.SetActive(cue!=null);
            speaker.text=name;message.text=line;
            if(cue!=null)action.text=cue;
        }
        public void PairVerdict(string name,string colour,Grade tone,string shape,Grade outline,string reason,Score score)
        {
            if(!ledger)
            {
                ledger=Rect(sheet,"Two treasures to weigh",0,29,1010,244);
                Frame(ledger,1010,244);
                seat=Type(ledger,"Dragon",0,79,560,50,38,sea);
                foreach(int s in new[]{-1,1})
                {
                    Panel(ledger,s*304,79,214,3,brass,false);
                    Diamond(ledger,s*180,79,10,gold);
                }
                Panel(ledger,0,16,3,57,brass,false);
                colourMark=Type(ledger,"Colour",-243,16,451,66,52,cream);
                shapeMark=Type(ledger,"Outline",243,16,451,66,52,cream);
                remark=Type(ledger,"Verdict",0,-50,930,56,39,sea);
                Panel(ledger,0,-124,615,78,brass);
                Panel(ledger,0,-119,615,77,gold);
                award=Type(ledger,"Award",0,-119,590,62,40,deep);
            }
            words.gameObject.SetActive(false);
            hunt.gameObject.SetActive(false);
            ledger.gameObject.SetActive(true);
            seat.text=name;
            colourMark.text=$"{colour}   {Score.Attribute(tone)}/40";
            shapeMark.text=$"{shape}   {Score.Attribute(outline)}/40";
            remark.text=reason;
            award.text=$"{score.Match} match + {score.Speed} speed = {score.Gold}";
        }
        public void Invite()=>Line("Hoard & Seek","Ready, young dragons?","Pinch or press Space");
        public void Say(string line)=>Line("The Collector",line,null);
        public void Shield(string details)=>Wish("A tiny knight's shield",details);
        public void Wish(string title,string details){request.text=title; hint.text=details;}
        public void Colour(string name,string details)
        {
            request.text=name.Contains(" and ")?name:name=="rectangular"?"Find a rectangle":"Find something "+name;
            hint.text=details;
        }
        public void Lens(Texture feed,bool visible,bool fresh=false,string note=null)
        {
            if(!visible){if(view)view.gameObject.SetActive(false);return;}
            if(!view)
            {
                view=Rect(sheet,"Private offering",650,-439,496,557);
                view.localRotation=Quaternion.Euler(-14,28,0);
                Frame(view,496,557);
                preview=Rect(view,"Eye",0,33,435,435).gameObject.AddComponent<RawImage>();
                preview.texture=feed;
                preview.uvRect=new UnityEngine.Rect(0,1,1,-1);
                description=Type(view,"",0,-222,458,74,34,cream);
            }
            view.gameObject.SetActive(true);
            preview.enabled=fresh;
            description.rectTransform.anchoredPosition=new Vector2(0,fresh?-222:0);
            description.text=note;
        }
        public void Finish(bool found)=>Line("Hunt rehearsal",found?"Shield found!":"Time’s up!",
            "Replay  ·  Pinch or Space");
        public void Request(float seconds,float journey,float dt,float limit=30)
        {
            if(ledger)ledger.gameObject.SetActive(false);
            hunt.gameObject.SetActive(true);
            words.gameObject.SetActive(false);
            int value=Mathf.CeilToInt(seconds);
            if(value!=second)
            {
                second=value;
                clock.text=second+"s";
                clock.color=sand.color=second<=5?Colour("FF9365"):gold;
            }
            sand.rectTransform.localScale=new Vector3(seconds/limit,1,1);
            // Let the player glance at the request without chasing it. Follow larger turns.
            float f=1-Mathf.Exp(-dt*7);
            var target=Quaternion.LookRotation(eye.forward,Vector3.up);
            float angle=Quaternion.Angle(following,target);
            if(angle>5)following=Quaternion.RotateTowards(following,target,(angle-5)*f);
            followingCentre=Vector3.Lerp(followingCentre,eye.position,f);
            var rot=Quaternion.Slerp(home,following,journey);
            var offset=Vector3.Lerp(new Vector3(0,.414f,1.73f),new Vector3(-.49f,.5f,1.73f),journey);
            sheet.SetPositionAndRotation(Vector3.Lerp(centre,followingCentre,journey)+rot*offset,
                                         rot*Quaternion.Euler(15*journey,-15*journey,0));
        }
        public void Dispose()
        {
            if(sheet)Object.Destroy(sheet.gameObject);
            Object.Destroy(tile);Object.Destroy(paper);
        }
    }
}
