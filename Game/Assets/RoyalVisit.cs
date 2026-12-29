using UnityEngine;

namespace Hoard
{
    public sealed partial class ColourVisit
    {
        static readonly string[] Titles={"Royal crown","Banquet vessel","Court wand"};
        static readonly string[] Terms={"Round  ·  Red or gold  ·  Emblem","Vessel  ·  Two colours  ·  Decorated",
                                        "Long  ·  Blue or green  ·  Pointed tip"};
        static readonly string[] Edicts={"Our coronation demands a crown.","We require a banquet vessel.",
                                          "The court requires a new wand."};
        static readonly string[] Details={"Round. Red or gold. Bear an emblem.",
            "A vessel. Two colours. Ornamentation.","Long. Blue or green. A distinct tip."};
        void RoyalBrief()
        {
            card.Line(Elder,t<3?Edicts[game.Commission]:t<7.6f?Details[game.Commission]:"Forty-five seconds. Do hurry.",
                t<3?null:"The court will hear your case");
        }

        Vector3 StagePoint(Transform bone,Vector3 offset)
            =>transform.InverseTransformPoint(bone.TransformPoint(offset));

        void Diadem(float amount)
        {
            cast.Joint(Actor,"tuft").localScale=Vector3.one*.29f;
            Vector3 centre=StagePoint(elderHead,new Vector3(0,.69f,-.08f));
            var a=Quaternion.Inverse(transform.rotation)*elderHead.rotation;
            var e=a.eulerAngles;
            cast.Prop("circlet",centre.x,centre.y,-centre.z,elderHead.lossyScale.x*amount,-e.y,-e.x,e.z);
        }

        // Keep shoulder, elbow and paw joined throughout the toast and wand flourish.
        Vector3 RaisePaw(float lift,float sweep)
        {
            var shoulder=cast.Joint(Actor,"upper1");
            var elbow=cast.Joint(Actor,"lower1");
            var paw=cast.Joint(Actor,"paw1");
            void Reach(Transform bone,Vector3 end,float rest)
            {
                var v=end-bone.localPosition;
                bone.localRotation=Quaternion.FromToRotation(Vector3.down,v);
                bone.localScale=new Vector3(1,v.magnitude/rest,1);
            }
            float upper=Vector3.Distance(new Vector3(.44f,1.46f,-.1f),new Vector3(.601f,1.075f,-.324f));
            float lower=Vector3.Distance(new Vector3(.601f,1.075f,-.324f),new Vector3(.49f,.868f,-.755f));
            elbow.localPosition=Vector3.Lerp(elbow.localPosition,new Vector3(1.02f,.9f,-.79f),lift);
            paw.localPosition=Vector3.Lerp(paw.localPosition,new Vector3(1.12f+.16f*sweep,1.43f+.12f*sweep,-1.29f),lift);
            Reach(shoulder,elbow.localPosition,upper);
            Reach(elbow,paw.localPosition,lower);
            paw.localRotation=Quaternion.Euler(-24*lift,0,9*sweep);
            return StagePoint(paw,new Vector3(.01f,.24f,-.19f));
        }

        void TryTreasure(int seat,float y,bool adopted)
        {
            float side=seat*2-1;
            float at=adopted?(Phase==Visit.Result?7:t):t;
            float appear=Ease(at/.5f);
            float retain=adopted?1:1-Ease((at-7.68f)/.78f);
            float travel=Ease((at-.51f)/1.16f)*retain;
            float test=Ease((at-1.85f)/.72f)*retain;
            float pose=Mathf.Sin(Mathf.Clamp01((at-2.37f)/2.01f)*Mathf.PI);
            int bits=game.Seals(seat);
            bool failed=!adopted && (bits&1)==0;
            int form=seat==0?game.Charm:game.Commission==1?4:3;
            bool thin=form==2 || form==6 || form==7;
            float size=.295f;
            float pitch=0,roll=0;
            Vector3 dest;
            Vector3 launch=new Vector3(side*.565f,y+.494f,-.51f);
            if(game.Commission==0)
            {
                float slip=failed?pose:0;
                elderHead.localRotation*=Quaternion.Euler(-10*pose,0,(failed?16:5)*pose);
                Diadem(1-travel);
                bool brim=seat==0 && (form==0 || form==1 || form==9 || form==3);
                float height=seat==1?.97f:brim?.77f:thin?.76f:1.03f;
                dest=StagePoint(elderHead,new Vector3(.064f*slip,height-.54f*slip,-.16f-.66f*slip));
                size=seat==1?.273f:brim?.407f:thin?.398f:.247f;
                pitch=brim?-68+slip*49:form==4?180:0;
                roll=slip*21+4*Mathf.Sin(life*3);
            }
            else
            {
                Diadem(1);
                float wave=adopted && Phase==Visit.Result?.22f*Mathf.Sin(life*2.4f):pose;
                var palm=RaisePaw(travel,wave);
                elderHead.localRotation*=Quaternion.Euler(0,-16*test,failed?-12*pose:0);
                if(game.Commission==1)
                {
                    float tilt=wave*(failed?55:22);
                    pitch=thin?-11:0;
                    roll=-tilt;
                    size=form==4?.245f:.233f;
                    dest=palm+new Vector3(.052f*wave,thin?.052f:.116f,-.019f);
                    for(int i=0;i<6;i++)
                    {
                        float f=Mathf.Repeat(i/6f+life*.98f,1);
                        cast.Prop(failed?"teardrop":"glint",dest.x+.113f+.055f*Mathf.Sin(i*2),
                            dest.y+(failed?-.41f*f:.066f+.166f*f),-dest.z+.05f,
                            (failed?.093f:.046f)*wave*Mathf.Sin(f*Mathf.PI),0,0,i*30);
                    }
                }
                else
                {
                    float angle=thin?66-36*wave:12-21*wave;
                    roll=angle;
                    float radius=thin?.178f:.12f;
                    size=thin?.426f:.216f;
                    Vector3 dir=Quaternion.Euler(0,0,angle)*Vector3.right;
                    dest=palm+(thin?dir*radius:Vector3.up*radius);
                    Vector3 tip=dest+(thin?dir*.207f:Vector3.up*.126f);
                    float burst=failed?.12f*wave:wave;
                    Stars(tip.x,tip.y,-tip.z+.06f,burst,.092f+.041f*wave);
                    cast.Prop("glint",tip.x,tip.y,-tip.z+.06f,.125f*burst,0,0,life*90);
                    if(failed)cast.Prop("cloud",tip.x,tip.y+.07f*pose,-tip.z,.071f*pose);
                }
            }
            Vector3 p=Vector3.Lerp(launch,dest,travel);
            p.y+=(game.Commission==0?.22f:.14f)*Mathf.Sin(travel*Mathf.PI);
            p.z-=.39f*Mathf.Sin(travel*Mathf.PI);
            Charm(seat,p.x,p.y,-p.z,size*appear*retain,pitch*travel,roll*travel);
            Stars(p.x,p.y,-p.z+.033f,appear*(1-test)*retain,.173f);
        }

        string Report(int seat)
        {
            int bits=game.Seals(seat);
            var labels=game.Commission switch {
                0=>"Round|Colour|Emblem",1=>"Vessel|Colours|Decor",_=>"Length|Colour|Tip"
            };
            var parts=labels.Split('|');
            return $"{parts[0]} {(bits%2)*(game.Commission==1?25:20)}   {parts[1]} {((bits>>1)%2)*(game.Commission==1?15:20)}   {parts[2]} {((bits>>2)%2)*10}";
        }
        void Court()
        {
            bool trial=Phase==Visit.Reward, pitch=Phase==Visit.Pitch;
            bool choosing=Phase==Visit.Deliberation, done=Phase==Visit.Result, adopted=game.Chosen;
            int seat=adopted?game.Winner:game.Speaker;
            float y=head.position.y-transform.position.y-1.04f;
            float turn=game.Hearing?(seat*2-1)*(trial?11*(1-Ease(t/1.2f)):16):0;
            float judge=choosing?Mathf.Sin(t*2.22f)*12:turn;
            cast.Prop("dais",0,y+.09f,-.19f,.344f);
            cast.Play(Actor,choosing || Phase==Visit.Question?"puzzle":"idle",life,0,y+.09f,-.19f,.298f,judge);
            elderHead.localRotation*=Quaternion.Euler(5+(pitch?5*Mathf.Sin(t*4):0),0,0);
            cast.Joint(Actor,"brow1").localPosition+=Vector3.up*(trial?.089f:.036f);
            if(trial || adopted)TryTreasure(seat,y,adopted);
            else Diadem(1);
            if(!ding && ((trial && t>1.28f) || (Phase==Visit.Proclamation && t>.25f)))
            {ding=true;magic.PlayOneShot(twinkle,.48f);}
            bool paying=trial || Phase==Visit.Proclamation;
            float coin=trial?t-5.35f:t-.91f;
            Score score=seat==0?game.Mine:game.Friend;
            int award=trial?score.Gold:ColourRound.Favour;
            if(paying && !called && coin>=0 && award>0){called=true;magic.PlayOneShot(twinkle,.74f);}
            for(int i=0;i<2;i++)
            {
                string name=i==0?"ember":"juniper";
                int s=i*2-1;
                bool active=i==seat;
                float x=s*1.017f;
                string pose=choosing?"hope":done?active?"proud":"idle":
                    adopted?t<(active?.58f:1.15f)?"hope":active?t<3.4f?"joy":"proud":"sulk":
                    trial && active && t>=4?score.Match>=55?"joy":score.Match>=30?"proud":"sulk":
                    game.Hearing && active?pitch?"proud":"hope":"idle";
                float clock=adopted?Mathf.Max(0,t-.58f):trial?Mathf.Max(0,t-4):life;
                float manual=(float)(Time.realtimeSinceStartupAsDouble-game.EmoteTime);
                if(i==0 && game.Hearing && game.Emote!=0 && manual<2.35f)
                {
                    clock=manual;
                    pose=game.Emote switch {5=>"joy",6=>"proud",7=>"hope",_=>"sulk"};
                }
                cast.Prop(i==0?"rose":"laurel",x,y,0,.276f);
                cast.Play(name,pose,clock,x,y,0,.255f,-s*24,pose=="joy");
                if(i==0 && game.Submitted && find.HasOffering)
                    find.ShowOffering(new Vector3(-.699f,y+.205f,-.421f),.317f,3*Mathf.Sin(life*2));
                else if(i==1 || game.Submitted)Charm(i,s*.699f,y+.162f,.417f,.21f,0,0,-s*15);
                int gold=i==0?game.Bank:game.OtherBank;
                if(!done && (choosing || adopted || game.Hearing && (i<seat || active && trial && coin>.9f)))
                    gold+=(i==0?game.Mine:game.Friend).Gold+(i==0?game.Bonus:game.OtherBonus);
                for(int j=0;j<Mathf.Min(5,(gold+69)/70);j++)
                    cast.Prop("hoard",x+s*.243f,y+.016f+j*.032f,.22f,.18f,64*j);
                if(!active || !paying || award<=0)continue;
                for(int j=0;j<Mathf.Min(9,(award+9)/10);j++)
                {
                    float f=coin-j*.128f;
                    if(f>0 && f<1)cast.Prop("coin",s*Mathf.Lerp(.22f,1.26f,f),y+.08f+.51f*(1-f)+1.46f*f*(1-f),
                        .35f,.19f,26*j,630*f,52*j);
                }
                if(adopted)Stars(x,y+.454f,.11f,Ease(coin/.43f),.396f);
            }
            string speaker=seat==0?"Ember":"Juniper";
            if(done)card.Line("Royal favour   ·   "+speaker,$"You  {game.Bank}      Juniper  {game.OtherBank}","Next decree   ·   Space");
            else if(adopted)card.Line("By royal decree",game.Decree,speaker+"   +20 royal favour");
            else if(choosing)card.Line(Elder,"We shall now choose.",$"Merit   {game.Mine.Match}  /  {game.Friend.Match}");
            else if(Phase==Visit.Podium)card.Line(Elder,game.Submitted?"Let each claimant be heard.":Verdict(),Titles[game.Commission]);
            else if(trial && t<4.4f)card.Line(Elder,game.Words,Report(seat));
            else if(trial)card.Line(speaker+"   ·   "+score.Gold+" gold",
                $"Object {game.Physical(seat)}   Wit {game.Craft(seat)}   Case {game.Case(seat)}",
                $"{score.Match} merit + {score.Speed} speed");
            else if(pitch)
            {
                string words=game.Words;
                if(words.Length>55)
                {
                    int cut=words.LastIndexOf(' ',55);
                    if(cut<words.Length-55)cut=words.Length/2;
                    words=t<3?words.Substring(0,cut).TrimEnd()+"…":"…"+words.Substring(cut).TrimStart();
                }
                card.Line(speaker,words,Titles[game.Commission]);
            }
            else card.Line(Elder,game.Words??"Approach, "+speaker+".",Report(seat));
        }
    }
}
