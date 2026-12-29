using UnityEngine;

namespace Hoard
{
    public sealed partial class ColourVisit
    {
        static readonly string[] Guests={"knight","fairy","mouse","frog","ant","hamster"};
        static readonly string[] Wishes={"A tiny knight's shield","A fairy's wand","A mouse's boat",
            "A frog's crown","A bridge for ants","A hamster's bed"};
        static readonly string[] Welcome={"","A fairy lost her wand!","Someone missed the ferry!",
            "His Majesty has a bare head!","An army at the riverbank!","Shh! It's nearly bedtime."};
        static readonly string[] Errand={"","Find a wand to aim her spells!","Find a boat for this little mouse!",
            "Find a crown for the frog king!","Build these ants a bridge!","Find a bed for our sleepy hamster!"};
        static readonly string[] Inspect={"","Which end fires the spell?","Where shall the captain sit?",
            "Will it fit between his eyes?","How many can cross at once?","Room to curl up?"};
        static readonly string[] Cue={"Quick, Sir Pip! Duck!","A little spark, please!","All aboard!",
            "Time for the royal bow!","Forward, march!","Sweet dreams, little one!"};
        // Charm indices travel with the authored ruling. No camera-derived names reach the stage.
        static readonly string[] Mini={"disc","ring","quill","tablet","mug","quilt","scoop","twine","marble","stopper","flask"};
        string JuniperLine()=>game.Guest switch {
            1=>game.PropIndex==3?"An enchanted crest! Now for a handle.":"A spellbook! Which end fires sparks?",
            2=>game.PropIndex==1?"A snug little hull. All aboard!":"A raft! Stay away from the edges.",
            3=>game.PropIndex==3?"A crown fit for a frog!":"A flat hat! Bow very carefully.",
            4=>game.PropIndex==2?"A broad path! March two abreast.":"One stepping stone. A few more?",
            5=>game.PropIndex==1?"A little nest to curl up in!":"A fine bunk. Add a blanket!",
            _=>ShieldLine(1)
        };

        void Introduce(float pop)
        {
            if(pop<=0)return;
            float x=Mathf.Lerp(-.58f,0,pop),y=.32f+.59f*pop+.14f*Mathf.Sin(pop*Mathf.PI);
            int count=game.Guest==4?3:1;
            for(int i=0;i<count;i++)
            {
                float bounce=Mathf.Sin(t*5+i*2);
                cast.Prop(Guests[game.Guest],x+(count==1?0:(i-1)*.18f*pop),y+.028f*bounce,.59f,
                    (count==1?.36f:.207f)*pop,16*Mathf.Sin(2*t+i),-10,5*bounce);
            }
            Stars(x,y+.16f,.61f,pop,.28f);
        }

        // Rotate about the geometric centre even for the old, bottom-pivoted treasures.
        void Charm(int seat,float x,float y,float z,float scale,float pitch=0,float roll=0,float yaw=0)
        {
            string mesh=seat==0?Mini[game.Charm]:Item;
            float pivot=mesh switch {
                "ring" or "disc" or "tablet" or "book" or "fernbook"=>.53f,
                "apple" or "mug" or "crown" or "starcup" or "heartcrown"=>.45f,_=>0
            };
            Vector3 offset=Quaternion.Euler(-pitch,-yaw,roll)*Vector3.up*(pivot*scale);
            cast.Prop(mesh,x-offset.x,y-offset.y,z+offset.z,scale,yaw,pitch,roll);
        }

        void Perform(int seat,float y,float beat,int match)
        {
            int s=2*seat-1;
            float x=s*.47f, h=y+.51f, z=.52f;
            float reveal=Ease(beat/.38f), spell=Ease((beat-1.04f)/.61f);
            float outScale=1-Ease((beat-5.88f)/.56f);
            float pop=spell*outScale;
            float time=Mathf.Max(0,beat-1.58f);
            float go=Ease(time/1.7f), sway=Mathf.Sin(time*5);
            bool full=match==80, miss=match==0;
            int form=seat==0?game.Charm:game.PropIndex switch {1=>4,2=>3,_=>0};
            bool narrow=form==2 || form==6 || form==7;
            bool flat=form==0 || form==1 || form==3 || form==9 || form==6;
            if(!called && beat>1.03f){called=true;magic.PlayOneShot(twinkle,.35f);}
            // A small second image blooms out of the portrait as the portrait settles.
            if(seat!=0 || !find.HasOffering)
                Charm(seat,x,h,z,.38f*reveal*(1-spell),0,0,12*Mathf.Sin(beat*3));
            Stars(x,h,z+.07f,reveal*(1-Ease((beat-1.42f)/.62f)),.236f-.11f*spell);
            if(pop<=0)return;
            float rise=Ease((beat-1.35f)/.48f)*outScale;
            switch(game.Guest)
            {
                case 0:
                    float duck=Ease(time/.39f)-Ease((time-1.08f)/.53f);
                    float peek=Ease((time-1.11f)/.59f);
                    cast.Prop("knight",x+s*.12f*peek,h+.17f-.3f*duck,.30f,.21f*rise,-s*16,0,s*15*peek);
                    Charm(seat,x,h,z,.385f*pop,0,narrow?58+sway*12:5*sway);
                    break;
                case 1:
                    float flick=Mathf.Repeat(time*.63f,1);
                    float snap=Mathf.Sin(Mathf.PI*flick);
                    float tip=x-s*.1f;
                    cast.Prop("fairy",x+s*.096f,h-.085f+.027f*sway,z,.225f*rise,-s*22,0,s*9*snap);
                    Charm(seat,tip,h+.019f+.047f*snap,z+.06f,(narrow?.34f:.176f)*pop,0,-s*(narrow?38+18*snap:22*snap));
                    for(int i=0;i<(full?6:2);i++)
                    {
                        float p=Mathf.Repeat(flick*2+i*.17f,1);
                        cast.Prop("glint",tip-s*(.068f+.092f*p)+.047f*Mathf.Sin(i*2),
                            h+.113f+(full?.26f*p:miss?-.16f*p:.11f*Mathf.Sin(p*3.14f)),z+.075f,
                            (miss?.022f:.061f)*pop*Mathf.Sin(p*Mathf.PI),0,0,i*33+time*135);
                    }
                    break;
                case 2:
                    float sail=miss?0:go;
                    float boat=x+s*(.105f-.214f*sail);
                    float wave=h-.064f+.021f*sway;
                    for(int i=0;i<5;i++)
                        cast.Prop("mist",x+(i-2)*.094f,h-.159f+.018f*Mathf.Sin(time*4+i),z+.02f,.112f*pop);
                    Charm(seat,boat,wave,z,(form==4?.225f:.306f)*pop,flat?-65:0,(full?5:17)*sway);
                    cast.Prop("mouse",miss?x-s*.15f:boat,wave+(form==4?.073f:.026f)+(miss?.065f:0),
                        z-.023f,.196f*rise,-s*19,0,(full?5:miss?6:19)*sway);
                    break;
                case 3:
                    float bow=Mathf.Pow(Mathf.Sin(time*2.2f),2);
                    float slip=full?0:Ease((time-.68f)/.76f);
                    cast.Prop("frog",x,h-.147f,z,.26f*rise,s*7,-19*bow,0);
                    Charm(seat,x+s*(miss?.18f:.038f)*slip,h+.172f-.061f*go-(miss?.225f:.056f)*slip,
                        z+.043f*bow+.08f*slip,.22f*pop,flat?-69:form==4?180:0,s*(slip*32+5*sway));
                    break;
                case 4:
                    Charm(seat,x,h-.042f,z,(full || narrow?.429f:.251f)*pop,flat?-74:0,miss?16*sway:0);
                    for(int i=0;i<3;i++)
                    {
                        float step=time*13-i*2;
                        float path=Ease((time-i*.46f)/2.15f);
                        float walk=miss?-.18f:full?-.206f+.412f*path:-.151f+.22f*path;
                        cast.Prop("ant",x+s*(walk+(miss?i*.088f:0)),h+.014f+.026f*Mathf.Abs(Mathf.Sin(step)),
                            z+(full && !narrow?(i%2-.5f)*.13f:0),.116f*rise,s*22,0,(full?7:18)*Mathf.Sin(step));
                    }
                    break;
                case 5:
                    float sleep=full?go:Mathf.Abs(sway)*.44f;
                    Charm(seat,x,h-.075f,z,(form==4?.24f:.331f)*pop,flat?-70:0,miss?sway*26:0);
                    cast.Prop("hamster",x+.087f*sleep,h-.022f+(full?.009f:.046f)*Mathf.Abs(sway),
                        z-.032f,.227f*rise,-9,0,69*sleep);
                    if(full)for(int i=0;i<3;i++)
                    {
                        float p=Mathf.Repeat(time*.48f+.33f*i,1);
                        cast.Prop("cloud",x-.117f-.04f*p,h+.088f+.145f*p,z,.049f*rise*go*Mathf.Sin(p*Mathf.PI));
                    }
                    break;
            }
        }
    }
}
