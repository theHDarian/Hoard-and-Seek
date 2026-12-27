using UnityEngine;
using UnityEngine.InputSystem;
using ByteDance.PICO.XR;

namespace Hoard
{
    // A self-contained rehearsal. No room, camera bridge, inventory or judge.
    public sealed class ShieldBriefing : Gathering
    {
        enum Beat { Gather, Brief, Depart, Search, Found, Timeout }
        Beat beat;
        float elapsed;
        bool paused;
        const float HuntSeconds=30, ExitTime=1.57f;
        readonly float[] levels=new float[256];
        float talk;
        bool summoned,sprinted;
        readonly HandAimState[] hands=new HandAimState[2];
        readonly bool[] armed=new bool[2];
        void Start()
        {
            SetUp("collector");
            voice.clip=Resources.Load<AudioClip>("CollectorBrief");
        }
        bool Advance()
        {
            var kb=Keyboard.current;
            bool pressed=kb!=null && (kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame);
#if UNITY_ANDROID && !UNITY_EDITOR
            for(int i=0;i<2;i++)
            {
                if(!PXR_HandTracking.GetAimState(i==0?HandType.HandLeft:HandType.HandRight,ref hands[i])
                    || (hands[i].aimStatus&HandAimStatus.AimRayValid)==0)
                {armed[i]=false;continue;}
                bool pinch=(hands[i].aimStatus&HandAimStatus.AimIndexPinching)!=0;
                pressed|=pinch && armed[i];
                armed[i]=!pinch;
            }
#elif UNITY_EDITOR
            pressed|=Mouse.current!=null && Mouse.current.leftButton.wasPressedThisFrame;
#endif
            return pressed;
        }
        void Enter(Beat next)
        {
            beat=next;
            elapsed=0;
            if(next==Beat.Brief)
            {
                summoned=sprinted=false;
                voice.Play();
            }
            if(next==Beat.Gather)
            {
                voice.Stop();flutter.Stop();magic.Stop();
                Place();
            }
            if(next==Beat.Depart)flutter.PlayOneShot(wings,.68f);
            if(next==Beat.Found || next==Beat.Timeout)
            {
                magic.PlayOneShot(twinkle,.38f);
                card.Place();
            }
        }

        void Update()
        {
            if(paused)return;
            float dt=Time.unscaledDeltaTime;
            if(!placed)
            {
                // Let XR supply its initial head pose before fixing the actors in the room.
                settling+=Mathf.Min(.05f,dt);
                if(settling<.45f)return;
                Place();
            }
            life+=dt;
            elapsed+=dt;
            var kb=Keyboard.current;
            bool action=Advance() && elapsed>.45f;
            if(kb!=null && kb.rKey.wasPressedThisFrame)Place();
            if(kb!=null && kb.xKey.wasPressedThisFrame)Enter(Beat.Gather);
            else switch(beat)
            {
                case Beat.Gather:
                    if(action)Enter(Beat.Brief);
                    break;
                case Beat.Brief:
                    if(!summoned && elapsed>=2.36f){summoned=true;magic.PlayOneShot(twinkle,.23f);}
                    if(elapsed>=9.55f)Enter(Beat.Depart);
                    break;
                case Beat.Depart:
                    if(!sprinted && elapsed>=.85f){sprinted=true;flutter.PlayOneShot(twinkle,.39f);}
                    if(elapsed>=ExitTime)Enter(Beat.Search);
                    break;
                case Beat.Search:
                    if(elapsed>=HuntSeconds)Enter(Beat.Timeout);
                    else if(action)Enter(Beat.Found);
                    break;
                default:
                    if(action){Place();Enter(Beat.Brief);}
                    break;
            }
            Perform();
            switch(beat)
            {
                case Beat.Gather: card.Invite();break;
                case Beat.Brief:
                    card.Say(elapsed<4.26f?"Our bravest knight is only... this tall!":
                             elapsed<7.86f?"Find him a shield in your room.":"Off you go!");
                    break;
                case Beat.Depart: card.Request(HuntSeconds,Ease(elapsed/ExitTime),dt);break;
                case Beat.Search: card.Request(HuntSeconds-elapsed,1,dt);break;
                default: card.Finish(beat==Beat.Found);break;
            }
        }
        void Perform()
        {
            cast.Begin(true);
            bool briefing=beat==Beat.Brief;
            bool here=beat==Beat.Gather || briefing || beat==Beat.Depart;
            float t=briefing?elapsed:0;
            float knight=Ease((t-2.32f)/.86f)*(1-Ease((t-7.44f)/.68f));
            float look=Ease((t-1.35f)/1.3f)*(1-Ease((t-4.1f)/.93f));
            float turn=beat==Beat.Depart?Ease(elapsed/.55f)*(1-Ease((elapsed-.84f)/.66f)):0;
            string act=!here?"inspect":t>7.8f?"approve":look>.25f?"inspect":"idle";
            cast.Play("collector",act,life,ElderX,0,0,.448f,18+21*look+31*turn);
            elderHead.localRotation*=Quaternion.Euler(here?11-19*look:0,0,0);
            float loud=0;
            if(briefing && voice.isPlaying)
            {
                voice.GetOutputData(levels,0);
                foreach(float s in levels)loud=Mathf.Max(loud,Mathf.Abs(s));
            }
            talk=Mathf.Lerp(talk,Mathf.Min(1,loud*5),Time.unscaledDeltaTime*19);
            jaw.localPosition+=Vector3.down*(talk*.105f);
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
            if(here)Juniper(beat==Beat.Depart?elapsed:0,knight,t);
            else{cast.Hide("juniper");friendShadow.enabled=false;}
            cast.End();
        }

        void OnApplicationPause(bool value)
        {
            paused=value;
            if(!value)SeeThrough();
            if(voice && beat==Beat.Brief)
            {
                if(value)voice.Pause();else voice.UnPause();
            }
        }

    }
}
