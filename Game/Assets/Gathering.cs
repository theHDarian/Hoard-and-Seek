using UnityEngine;
using ByteDance.PICO.XR;

namespace Hoard
{
    public abstract class Gathering : MonoBehaviour
    {
        protected float life,settling;
        protected bool placed;
        protected Theatre cast;
        protected ErrandCard card;
        protected Transform head,elderHead,jaw,friendHead,leftFoot,rightFoot;
        protected AudioSource voice,flutter,magic;
        protected AudioClip wings,twinkle;
        protected SpriteRenderer elderShadow,friendShadow;
        Texture2D shade;
        Sprite shadowSprite;
        protected const float ElderX=-.76f,FriendX=.77f;
        protected static float Ease(float t)=>Mathf.SmoothStep(0,1,t);
        protected void SetUp(string elder)
        {
            SeeThrough();
            head=Camera.main.transform;
            cast=new Theatre(transform);
            cast.Load("Errand");
            if(elder=="sovereign")cast.Load("Court");
            elderHead=cast.Joint(elder,"head");
            jaw=cast.Joint(elder,"jaw");
            friendHead=cast.Joint("juniper","head");
            leftFoot=cast.Joint("juniper","foot-1");
            rightFoot=cast.Joint("juniper","foot1");
            Shadows();
            card=new ErrandCard(Camera.main);
            voice=Source(elder,new Vector3(ElderX,1.12f,-.12f));
            flutter=Source("Flight",new Vector3(FriendX,.7f,0));
            magic=Source("Magic",new Vector3(0,.86f,-.46f));
            wings=Resources.Load<AudioClip>("Wings");
            twinkle=Resources.Load<AudioClip>("Treasure");
            var air=Source("Air",Vector3.up);
            air.clip=Resources.Load<AudioClip>("Breeze");
            air.loop=true;
            air.volume=.12f;
            air.Play();
        }
        protected void KnightBrief(float t)=>card.Say(t<4.26f?"Our bravest knight is only... this tall!":
                             t<7.86f?"Find him a shield in your room.":"Off you go!");
        protected void Summon(float knight,float t)
        {
            if(knight>0)
            {
                float rise=Mathf.Sin(knight*Mathf.PI);
                float x=Mathf.Lerp(-.58f,.018f,knight);
                float y=Mathf.Lerp(.32f,.91f,knight)+.14f*rise+.024f*Mathf.Sin(t*4);
                cast.Prop("knight",x,y,.59f,.36f*knight,18*Mathf.Sin(t*2.1f),-12,5*Mathf.Sin(t*3));
                for(int i=0;i<8;i++)
                {
                    float p=Mathf.Repeat(i*.37f+t*.76f,1);
                    cast.Prop("glint",x+.225f*Mathf.Sin(i*4.7f+t),y-.04f+.46f*p,.58f+.14f*Mathf.Cos(i*4.7f+t),
                        knight*.052f*Mathf.Sin(p*Mathf.PI),0,0,t*42);
                }
            }
        }
        protected static void SeeThrough()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            PXR_Manager.EnableVideoSeeThrough=true;
#endif
        }
        AudioSource Source(string label,Vector3 position)
        {
            var node=new GameObject(label);
            node.transform.SetParent(transform,false);
            node.transform.localPosition=position;
            var a=node.AddComponent<AudioSource>();
            a.playOnAwake=false;
            a.spatialBlend=.72f;
            a.dopplerLevel=0;
            a.minDistance=2.6f;
            a.rolloffMode=AudioRolloffMode.Linear;
            return a;
        }
        void Shadows()
        {
            shade=new Texture2D(128,128,TextureFormat.RGBA32,false);
            for(int y=0;y<128;y++)for(int x=0;x<128;x++)
            {
                float u=(x-63.5f)/63.5f,v=(y-63.5f)/63.5f;
                float a=Mathf.Max(0,1-u*u-v*v);
                shade.SetPixel(x,y,new Color(.068f,.042f,.115f,.64f*a*a));
            }
            shade.Apply(false,true);
            shadowSprite=Sprite.Create(shade,new Rect(0,0,128,128),Vector2.one*.5f,128,0,SpriteMeshType.FullRect);
            SpriteRenderer Under(float x,float width,float depth)
            {
                var obj=new GameObject("Contact");
                obj.transform.SetParent(transform,false);
                obj.transform.localPosition=new Vector3(x,.01f,0);
                obj.transform.localRotation=Quaternion.Euler(90,0,0);
                obj.transform.localScale=new Vector3(width,depth,1);
                var r=obj.AddComponent<SpriteRenderer>();
                r.sprite=shadowSprite;
                return r;
            }
            elderShadow=Under(ElderX,1.9f,1.63f);
            friendShadow=Under(FriendX,1.48f,1.28f);
        }

        protected void Place()
        {
            // SampleScene requests floor tracking, with a fallback for device origins.
            var yaw=Quaternion.Euler(0,head.eulerAngles.y,0);
            var feet=head.position+yaw*Vector3.forward*2.36f;
            float floor=head.root.position.y;
            float height=head.position.y-floor;
            feet.y=height>.65f && height<2.4f?floor:head.position.y-1.55f;
            transform.SetPositionAndRotation(feet,yaw);
            card.Place();
            placed=true;
        }

        protected void Juniper(float exit,float knight,float t)
        {
            float dash=Ease((exit-.24f)/.76f);
            float vanish=Ease((exit-.81f)/.24f);
            float x=FriendX+dash*.72f,z=.075f-dash*.46f;
            float stride=dash*Mathf.PI*5;
            float bounce=.095f*Mathf.Abs(Mathf.Sin(stride));
            friendShadow.enabled=vanish<1;
            friendShadow.transform.localPosition=new Vector3(x,.01f,-z);
            friendShadow.color=new Color(1,1,1,1-vanish);
            if(vanish<1)
            {
                bool jump=t>8.15f;
                cast.Play("juniper",jump?"joy":t>1.2f?"hope":"idle",jump?t-8.15f:life+.6f,
                    x,bounce,z,.351f*(1-vanish),Mathf.Lerp(-22-22*knight,107,Ease(exit/.36f)));
                friendHead.localRotation*=Quaternion.Euler(18-16*knight-27*dash,0,0);
                float kick=Mathf.Sin(stride);
                leftFoot.localRotation*=Quaternion.Euler(kick*46,0,0);
                rightFoot.localRotation*=Quaternion.Euler(-kick*46,0,0);
                leftFoot.localPosition+=new Vector3(0,Mathf.Max(0,kick)*.19f,kick*.22f);
                rightFoot.localPosition+=new Vector3(0,Mathf.Max(0,-kick)*.19f,-kick*.22f);
            }
            float puff=Mathf.Clamp01((exit-.77f)/.8f);
            if(puff<=0 || puff>=1)return;
            for(int i=0;i<15;i++)
            {
                float a=i*2.4f,spread=(.14f+.53f*puff)*(1-.24f*(i%3));
                float size=Mathf.Sin(Mathf.PI*Mathf.Sqrt(puff));
                float px=x+Mathf.Cos(a)*spread,py=.42f+Mathf.Sin(a)*spread+.33f*puff;
                cast.Prop(i%3==0?"cloud":"mist",px,py,z+.24f*Mathf.Sin(i*3.4f),size*(.34f+.054f*(i%4)));
                cast.Prop("glint",px+.16f*Mathf.Cos(a),py+.23f*Mathf.Sin(a),z+.42f,size*.096f,0,0,40*i+120*puff);
            }
        }
        protected virtual void OnDestroy()
        {
            cast?.Dispose();card?.Dispose();
            if(shadowSprite)Destroy(shadowSprite);
            if(shade)Destroy(shade);
        }
    }
}
