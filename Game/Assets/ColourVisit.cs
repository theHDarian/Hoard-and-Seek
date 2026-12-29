using UnityEngine;

namespace Hoard
{
    public sealed partial class ColourVisit : Gathering
    {
        string Elder=>game.Royal?"The Sovereign":game.Knight?"The Collector":"The Treasure Hunter";
        string Actor=>game.Royal?"sovereign":game.Knight?"collector":"hunter";
        static readonly string[] Names={"red","blue","green","yellow","round","rectangular"};
        static readonly string[] Objects={"apple","mug","book","crown"};
        static readonly string[] Greetings={"My hoard needs a splash of colour!","Ah, a new hunt!","This time...","Let's try sunshine!",
            "Dragons!","Four corners, please!",
            "Dragons!","Four corners, please!","A new hunt!","Let's see...",
            "Oh, I know!","This time...","Bright as the sun!","One more treasure!"};
        static readonly string[] Tales={"Red, even with a bite missing!","Blue as the sky, stars and all!","Green beyond that golden fern!","A yellow crown fit for a dragon!",
            "Almost round. Who took a bite?","Four fine corners on that book!"};
        static readonly string[] PairTales={
            "Lovely red, but who took a bite?","Four fine corners. A green cover!",
            "Blue indeed! Only the rim is round.","Blue, but the handle sticks out.",
            "A green book with four corners!","Green and four fine corners!",
            "Bright yellow, with pointy peaks!","Yellow, but look at those peaks!"};
        readonly AudioClip[] lines=new AudioClip[ColourRound.PromptCount+3];
        ColourRound game;
        readonly float[] levels=new float[256];
        ColourLink link;
        FindCutout find;
        Transform left,right,beard,lens;
        Visit last;
        float arrival,t,volume;
        bool ding,called;
        int focus=-1;
        string Hue=>Names[game.ColourIndex];
        string Outline=>Names[game.ShapeIndex];
        string Target=>game.Paired?Hue+" and "+Outline:Names[game.Prompt];
        string ShieldToken=>game.Use==ShieldUse.Catch?"ring":game.Use==ShieldUse.Parry?"rod":"disc";
        string Item=>game.Royal?game.Commission switch {
            0=>"heartcrown",1=>"starcup",_=>"fernbook"
        }:Objects[game.PropIndex];
        bool RoundFind=>game.ShapeIndex==ColourRound.RoundPrompt;
        bool Shape=>!game.Knight && game.Prompt>=ColourRound.RoundPrompt;
        float RevealTime=>game.Prompt==0?3.6f:1.72f;
        Visit Phase=>game.Phase;

        void Start()
        {
            int mode=ColourLink.TinyKnight();
            game=new ColourRound(mode>0,mode==2,mode==3,mode==4);
            SetUp(Actor);
            if(game.Royal){cast.Load("Conjure");cast.Load("Decree");}
            if(game.Stories){cast.Load("Visitors");cast.Load("Conjure");}
            left=cast.Joint("juniper","paw-1");
            right=cast.Joint("juniper","paw1");
            beard=cast.Joint(Actor,"beard");
            if(!game.Knight)lens=cast.Joint("hunter","lens");
            find=new FindCutout(transform);
            if(game.Knight)voice.clip=Resources.Load<AudioClip>("CollectorBrief");
            else for(int i=0;i<lines.Length;i++)lines[i]=Resources.Load<AudioClip>("Hunter"+i);
            link=new ColourLink(game,Place,find);
        }
        void Speak(int i)
        {
            voice.clip=lines[i];
            voice.Play();
        }
        void Changed()
        {
            ding=called=false;
            switch(Phase)
            {
                case Visit.Brief:
                    find.ClearOffering();
                    // Clips 4–6 are the original shared inspection and award cues.
                    Place();
                    if(game.Royal || game.Guest!=0)magic.PlayOneShot(twinkle,.32f);
                    else if(game.Knight)voice.Play();
                    else Speak(Shape?game.Prompt+3:game.Prompt);
                    break;
                case Visit.Depart: flutter.PlayOneShot(wings,.7f); break;
                case Visit.Frame:
                    find.ClearOffering();
                    if(last==Visit.Hunt){Place();arrival=life;flutter.PlayOneShot(wings,.33f);}
                    if(last==Visit.Inspect)voice.Stop();
                    break;
                case Visit.Inspect: Place(); if(!game.Knight)Speak(4); break;
                case Visit.Wait:
                    if(!game.Submitted)find.ClearOffering();
                    Place(); magic.PlayOneShot(twinkle,.28f); break;
                case Visit.Reunion:
                    Place(); flutter.PlayOneShot(wings,.7f); break;
                case Visit.Podium:
                    focus=-1; break;
                case Visit.Result: magic.PlayOneShot(twinkle,.42f); break;
            }
            last=Phase;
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
            double now=Time.realtimeSinceStartupAsDouble;
            life+=dt;
            game.Tick(now);
            link.Expire();
            if(Phase!=last)Changed();
            t=(float)(now-game.Entered);
            cast.Begin(game.Knight);
            bool podium=Phase==Visit.Podium || Phase==Visit.Result || game.Hearing ||
                Phase==Visit.Deliberation || Phase==Visit.Proclamation;
            elderShadow.enabled=!podium;
            friendShadow.enabled=false;
            if(Phase!=Visit.Reunion && !podium)find.Show(0,Vector3.zero,0,0);
            if(game.Royal && podium)Court();
            else if(game.Hearing)Hearing();
            else if(podium)Podium();
            else Room(now,dt);
            cast.End();
            if(!link.Online)
            {
                card.Lens(null,false);
                card.Line("Hoard & Seek",link.Failed?"Reconnect the Windows panel":game.Royal?"Open Play Royal Commission on PC":game.Stories?"Open Play Interpretation on PC":game.Knight?"Open Play Tiny Knight on PC":"Open Play Appraisal on PC");
            }
        }

        void Room(double now,float dt)
        {
            bool frame=Phase==Visit.Frame, review=Phase==Visit.Review;
            bool opening=Phase==Visit.Gather || Phase==Visit.Brief || Phase==Visit.Depart;
            bool briefing=Phase==Visit.Brief;
            bool showing=Phase==Visit.Reunion;
            cast.Hide("ember");
            if(!opening && !showing)cast.Hide("juniper");
            float approach=frame || review || Phase==Visit.Inspect?Ease((life-arrival)/.94f):1;
            float x=Mathf.Lerp(-2.14f,ElderX,approach);
            float y=.066f*Mathf.Abs(Mathf.Sin(approach*Mathf.PI*3));
            float z=.16f*approach;
            float knight=game.Knight && briefing?Ease((t-2.32f)/.86f)*(1-Ease((t-7.44f)/.68f)):0;
            float look=game.Knight && briefing?Ease((t-1.35f)/1.3f)*(1-Ease((t-4.1f)/.93f)):0;
            bool study=Phase==Visit.Inspect || review || look>.25f || !game.Knight && briefing && t>.85f && t<game.BriefLength-.68;
            float turn=showing?Ease(t/.95f):0;
            string act=study?"inspect":Phase==Visit.Wait && game.Submitted?"approve":"idle";
            if(game.Knight && briefing && t>7.8f)act="approve";
            if(game.Knight && opening)z=0;
            if(game.Royal)act=study?"puzzle":"idle";
            cast.Play(Actor,act,life,x,y,z,game.Royal?.397f:game.Knight?.448f:.423f,18+turn*26+21*look);
            elderShadow.transform.localPosition=new Vector3(x,.01f,-z);
            elderHead.localRotation*=Quaternion.Euler(game.Knight && opening?11-19*look:study?2:9,0,0);
            if(game.Royal)Diadem(1);
            voice.transform.localPosition=new Vector3(x,1.08f,-z);
            if(act!="approve")Talk(dt);
            if(opening)
            {
                float exit=Phase==Visit.Depart?t:0;
                Juniper(exit,game.Knight?knight:briefing?Ease(t/1.4f):0,briefing?t:0);
                if(exit>.81f && !ding){ding=true;flutter.PlayOneShot(twinkle,.38f);}
            }
            if(game.Knight && briefing)
            {
                if(!ding && t>=2.36f){magic.PlayOneShot(twinkle,.23f);ding=true;}
                if(game.Royal)
                {
                    cast.Prop("writ",0,1.07f+.029f*Mathf.Sin(t*3),.54f,.52f*knight,12*Mathf.Sin(2*t),-10);
                    Stars(0,1.07f,.57f,knight,.36f);
                }
                else if(game.Guest==0)Summon(knight,t);
                else Introduce(knight);
            }
            else if(briefing)
            {
                float at=t-RevealTime;
                float pop=Ease(at/.4f)*(1-Ease((t-(float)game.BriefLength+.54f)/.5f));
                if(pop>0)
                {
                    if(!ding){magic.PlayOneShot(twinkle,.28f);ding=true;}
                    var pos=transform.InverseTransformPoint(lens.TransformPoint(.159f,.532f,-.069f));
                    var p=Vector3.Lerp(pos,new Vector3(.012f,1.19f,-.46f),pop);
                    string icon=Shape?(RoundFind?"disc":"tablet"):"seal"+Target;
                    if(game.Paired)icon+=Hue;
                    cast.Prop(icon,p.x,p.y-pop*.19f,-p.z+.15f,.39f*pop,12*Mathf.Sin(at*3));
                    Stars(p.x,p.y,-p.z+.21f,pop,.26f);
                }
            }
            if(showing)Return();
            bool fresh=review || link.Fresh;
            card.Lens(link.Feed,frame || review,fresh,review?"Confirm this view?":
                game.Notice??(fresh?(Shape?"Show the whole outline":"Centre your treasure"):"Waiting for the PS3 Eye"));
            switch(Phase)
            {
                case Visit.Gather:
                    card.Line("Hoard & Seek","Ready, young dragons?","Begin   ·   Space"); break;
                case Visit.Brief:
                    if(game.Royal){RoyalBrief();break;}
                    if(game.Guest!=0){card.Say(t<3?Welcome[game.Guest]:t<7.86f?Errand[game.Guest]:"Off you go!");break;}
                    if(game.Knight){KnightBrief(t);break;}
                    card.Line(Elder,t<RevealTime?Greetings[game.Prompt]:
                        game.Paired?"Find something "+Target+"!":
                        Shape && t>3.82f?(RoundFind?"Show me its whole outline!":"Squares count too!"):
                        "Bring me something "+Target+"!");break;
                case Visit.Depart: case Visit.Hunt: case Visit.Frame: case Visit.Review:
                    string hint=review?"Confirm   ·   X to retake":frame?"Capture   ·   X to go back":"Space to offer   ·   P to pass";
                    if(game.Royal)card.Wish(Titles[game.Commission],Terms[game.Commission]);
                    else if(game.Stories)card.Wish(Wishes[game.Guest],hint);
                    else if(game.Knight)card.Shield(hint);
                    else card.Colour(game.Paired?Title(Target):Target,hint);
                    card.Request(Phase==Visit.Depart?(float)game.Limit:(float)game.Left(now),Phase==Visit.Depart?Ease(t/1.57f):1,dt,(float)game.Limit);
                    break;
                case Visit.Inspect: card.Line(Elder,game.Royal?"Even the smallest flaw shall be noted.":game.Guest!=0?Inspect[game.Guest]:game.Knight?"Now, where could he hide?":"Let me take a closer look...");break;
                case Visit.Wait:
                    string line=game.Submitted?"Sealed! You can put it down.":game.Outcome switch{
                        ColourResult.Pass=>"You passed this hunt.",
                        ColourResult.Error=>game.Knight?"I lost my place! No verdict.":"My lens failed. No verdict.",
                        ColourResult.Unclear=>"No clear view in time.",
                        _=>"Time’s up! Put your find down."};
                    card.Line(Elder,line,game.FriendReady(now)?"Juniper is ready":"Juniper is hunting");break;
                case Visit.Reunion:
                    card.Line(t<3.68f?"Juniper":Elder,t<3.68f?"Look what I found!":"To the podium!");break;
            }
        }
        void Talk(float dt)
        {
            float peak=0;
            if(voice.isPlaying)
            {
                voice.GetOutputData(levels,0);
                foreach(float level in levels)peak=Mathf.Max(peak,Mathf.Abs(level));
            }
            volume=Mathf.Lerp(volume,Mathf.Min(1,peak*6),dt*16);
            Vector3 move=Vector3.down*(volume*.052f);
            jaw.localPosition+=move;
            beard.localPosition+=move;
        }
        void Stars(float x,float y,float z,float scale,float radius)
        {
            for(int i=0;i<9;i++)
            {
                float a=i*2.4f+life*.6f;
                float r=radius*(1+.14f*Mathf.Sin(3*life+i));
                cast.Prop("glint",x+r*Mathf.Cos(a),y+r*Mathf.Sin(a),z,
                    (.064f+.039f*Mathf.Sin(i*3+6*life))*scale,0,0,i*18+life*71);
            }
        }
        void Return()
        {
            float enter=Ease(t/1.1f);
            float lift=Ease((t-1.47f)/.88f);
            float fade=1-Ease((t-5.01f)/.66f);
            float x=FriendX+(1-enter)*1.38f;
            float bounce=.084f*Mathf.Abs(Mathf.Sin(enter*3*Mathf.PI));
            float y=.01f+bounce;
            friendShadow.enabled=true;
            friendShadow.transform.localPosition=new Vector3(x,.01f,-.15f);
            friendShadow.color=Color.white;
            cast.Play("juniper","proud",life,x,y,.15f,.356f,-27-15*lift);
            friendHead.localRotation*=Quaternion.Euler(15-12*lift,0,0);
            leftFoot.localRotation*=Quaternion.Euler(36*Mathf.Sin(enter*3*Mathf.PI),0,0);
            rightFoot.localRotation*=Quaternion.Euler(-36*Mathf.Sin(enter*3*Mathf.PI),0,0);
            var paws=transform.InverseTransformPoint((left.position+right.position)*.5f);
            Vector3 start=paws+new Vector3(-.05f,.116f,-.09f);
            Vector3 end=new Vector3(.008f,1.14f+.028f*Mathf.Sin(life*3),-.69f);
            var p=Vector3.Lerp(start,end,lift);
            if(!ding && t>1.58f){magic.PlayOneShot(twinkle,.66f);ding=true;}
            if(!game.Knight && !called && t>3.6f){Speak(6);called=true;}
            float swap=find.Available?Ease((lift-.14f)/.43f):0;
            float size=(.262f+.23f*lift)*(1-swap)*fade;
            cast.Prop(Item,p.x,p.y-size*.47f,-p.z,size,-21+lift*26);
            find.Show(game.PropIndex,p,.56f*swap*fade,4*Mathf.Sin(2*life));
            Stars(p.x,p.y,-p.z+.04f,lift*fade,.331f);
        }

        static string Title(string text)=>char.ToUpperInvariant(text[0])+text.Substring(1);
        string PairReason()
        {
            string colour=game.MyColour switch {
                Grade.Strong=>"Mostly "+Hue+".",
                Grade.Partial=>"A patch of "+Hue+".",
                _=>"Too little "+Hue+"."
            };
            string shape=game.MyShape switch {
                Grade.Strong=>RoundFind?"A fine circle!":"Four square corners!",
                Grade.Partial=>RoundFind?"Almost round!":"Nearly a rectangle!",
                _=>RoundFind?"No circle here.":"No rectangle here."
            };
            return colour+" "+shape;
        }
        string Verdict()
        {
            if(Shape && game.Submitted)return game.Outcome switch
            {
                ColourResult.Strong=>RoundFind?"A circle all the way round!":"Four square corners. Splendid!",
                ColourResult.Partial=>RoundFind?"Almost a circle!":"Almost a rectangle!",
                _=>RoundFind?"That outline isn't round.":"No rectangle this time."
            };
            return game.Outcome switch
            {
                ColourResult.Strong=>"Mostly "+Target+". A perfect match!",
                ColourResult.Partial=>"A generous patch of "+Target+"!",
                ColourResult.Miss=>game.Seen=="other"?"Too little "+Target+" this time.":"I see "+game.Seen+". Too little "+Target+".",
                ColourResult.Error=>game.Knight?"I lost my place! No verdict.":"Lens trouble. No verdict.",
                ColourResult.Unclear=>"No clear view in time.",
                ColourResult.Pass=>"You passed this hunt.",
                _=>"Time ran out this hunt."
            };
        }
        string ShieldLine(int who)
        {
            if(who==1)return game.PropIndex switch {
                2=>"A whole book of hiding places!",
                0=>"Cover AND lunch! Who took a bite?",
                _=>"Hide behind it. Tea afterwards!"
            };
            return game.Use switch {
                ShieldUse.Catch=>"Catch a lance! Mind that hole!",
                ShieldUse.Parry=>"A neat parry! One arrow at a time.",
                _=>game.Number%2==0?"Room to hide, plume and all!":"A fine wall! Where did he go?"
            };
        }
        void HideAndPeek(int side,float y,float beat)
        {
            // Start above the find, duck behind it, then peek over the rim.
            float appear=Ease((beat-.12f)/.39f)*(1-Ease((beat-5.68f)/.5f));
            float duck=Ease((beat-.82f)/.4f);
            float peek=Ease((beat-1.64f)/.48f);
            float x=side*(.485f+.13f*peek);
            float height=y+.711f-.297f*duck+.226f*peek+.012f*Mathf.Sin(beat*5);
            cast.Prop("knight",x,height,.214f,.244f*appear,-side*(14+9*Mathf.Sin(beat*4)),0,side*14*peek);
        }
        void Hearing()
        {
            float y=head.position.y-transform.position.y-1.04f;
            int seat=game.Speaker, side=seat*2-1;
            bool pitch=Phase==Visit.Pitch, reward=Phase==Visit.Reward;
            bool paid=reward && game.Payout>0;
            float coin=t-.84f;
            cast.Prop("dais",0,y+.099f,-.21f,.335f);
            cast.Play(Actor,pitch?"inspect":paid?"approve":reward?"idle":"puzzle",
                      life,0,y+.099f,-.21f,.309f,side*19);
            elderHead.localRotation*=Quaternion.Euler(6,0,0);
            if(!ding && (paid?coin>=0:t>.18f))
            {
                magic.PlayOneShot(twinkle,paid?.76f:.19f);
                ding=true;
            }
            for(int i=0;i<2;i++)
            {
                int s=i*2-1;
                float x=s*1.01f;
                bool active=i==seat;
                string name=i==0?"ember":"juniper";
                string pose=active?(pitch?"proud":"hope"):"idle";
                float clock=life;
                float tilt=0;
                if(pitch && !active)
                    tilt=s*12*Ease(t/.4f);
                if(paid)
                {
                    clock=t;
                    pose="joy";
                    if(!active && coin>.45f)
                    {
                        clock=coin-.45f;
                        pose=game.Gain>=-10?"sulk":"hope";
                        tilt=game.Overtook?s*14*Mathf.Sin(clock*6)*Mathf.Exp(-clock):0;
                    }
                }
                float manual=(float)(Time.realtimeSinceStartupAsDouble-game.EmoteTime);
                if(i==0 && game.Emote!=0 && manual<2.35f)
                {
                    clock=manual;
                    pose=game.Emote switch {5=>"joy",6=>"proud",7=>"hope",_=>"sulk"};
                    tilt=game.Emote==7?22*Mathf.Sin(manual*2.6f):0;
                }
                cast.Prop(i==0?"rose":"laurel",x,y,0,.276f);
                cast.Play(name,pose,clock,x,y,0,.256f,-s*(active?21:34));
                cast.Joint(name,"head").localRotation*=Quaternion.Euler(0,0,tilt);
                if(i==0 && find.HasOffering)
                    find.ShowOffering(new Vector3(-.664f,y+.206f,-.39f),.324f,3*Mathf.Sin(2*life));
                else if(i==0 && game.Stories)Charm(0,-.69f,y+.19f,.32f,.22f);
                else cast.Prop(i==0?ShieldToken:Item,x-s*.268f,y+.026f,.292f,.18f,-s*16+9*Mathf.Sin(2*life));
                int bank=i==0?game.Bank+game.Mine.Gold+game.Bonus:game.OtherBank+game.Friend.Gold+game.OtherBonus;
                for(int j=0;j<Mathf.Min(5,(bank+69)/70);j++)
                    cast.Prop("hoard",x+s*.246f,y+.02f+j*.032f,.227f,.19f,64*j);
                if(!active || !paid)continue;
                for(int j=0;j<game.Payout/5;j++)
                {
                    float f=coin-j*.14f;
                    if(f>0 && f<1)cast.Prop("coin",s*Mathf.Lerp(.22f,1.26f,f),
                        y+.06f+.54f*(1-f)+1.43f*f*(1-f),.346f,.196f,26*j,630*f,52*j);
                }
                Stars(x,y+.56f,.08f,Ease(coin/.4f),.422f);
            }
            string speaker=seat==0?"Ember":"Juniper";
            string cue=reward?$"+{game.Payout} gold   ·   {game.Bank+game.Mine.Gold+game.Bonus} to {game.OtherBank+game.Friend.Gold+game.OtherBonus}":
                pitch?Wishes[game.Guest]:seat==0?"Answer or decline on PC":"Juniper's turn";
            string words=game.Words??"One more question...";
            if(pitch && words.Length>55)
            {
                int cut=words.LastIndexOf(' ',55);
                if(cut<words.Length-55)cut=words.Length/2;
                words=t<3?words.Substring(0,cut).TrimEnd()+"…":"…"+words.Substring(cut).TrimStart();
            }
            card.Line(pitch?speaker:reward?Elder:"For "+speaker,words,cue);
        }
        void Podium()
        {
            bool done=Phase==Visit.Result;
            float progress=done?1:Ease(t/.84f);
            float at=t-.85f;
            int who=done || at<0?-1:at<game.VerdictTime?0:1;
            if(who<0 && !done)find.Show(0,Vector3.zero,0,0);
            float beat=who<0?0:at-who*(float)game.VerdictTime;
            Score points=who==0?game.Mine:game.Friend;
            if(who!=focus)
            {
                focus=who;ding=called=false;
                if(!game.Knight && who>=0 && points.Match==80)Speak(5);
            }
            bool trial=game.Knight && (who==1 || who==0 && game.Submitted);
            float verdict=trial?beat-(game.Stories?2.25f:1.64f):beat;
            if(!ding && verdict>=1.36f && points.Gold>0)
            {magic.PlayOneShot(twinkle,.76f);ding=true;}
            float baseY=head.position.y-transform.position.y-1.04f;
            float y=Mathf.Lerp(.08f,baseY,progress);
            float side=who<0?0:2*who-1;
            voice.transform.localPosition=new Vector3(0,y+.85f,.2f);
            cast.Prop("dais",0,y+.099f,-.21f,.335f*progress);
            cast.Play(Actor,who<0?"idle":verdict<.44f?"inspect":points.Gold>0?"approve":"puzzle",
                life,Mathf.Lerp(ElderX,0,progress),Mathf.Lerp(0,y+.099f,progress),.16f-.37f*progress,
                Mathf.Lerp(.423f,.309f,progress),18*(1-progress)+side*19);
            elderHead.localRotation*=Quaternion.Euler(6,0,0);
            for(int i=0;i<2;i++)
            {
                int s=2*i-1;
                float x=1.01f*s;
                bool active=who==i;
                var score=i==0?game.Mine:game.Friend;
                string name=i==0?"ember":"juniper";
                string pose=active && verdict>.49f?score.Match==80?"joy":score.Match>0?"proud":
                    game.Submitted?"sulk":"idle":done || who>i?score.Gold>0?"proud":"idle":"hope";
                cast.Prop(i==0?"rose":"laurel",x,y,0,.276f*progress);
                cast.Play(name,pose,active?Mathf.Max(0,verdict-.49f):life+i*.71f,
                    i==0?x:Mathf.Lerp(FriendX,x,progress),y,0,i==0?.256f*progress:Mathf.Lerp(.356f,.256f,progress),-s*21,active);
                if(i==0 && game.Submitted && find.HasOffering && (done || who>=0))
                {
                    // Let the real silhouette float between Ember and the Elder,
                    // then settle at the inner edge of Ember's velvet podium.
                    float lift=active && game.Stories?Ease(beat/.42f)*(1-Ease((beat-1.04f)/.66f)):
                        active?Ease(beat/.54f)*(1-Ease((beat-(float)game.VerdictTime+.65f)/.62f)):0;
                    float size=Mathf.Lerp(.324f,.476f,lift);
                    var pos=new Vector3(-.664f+.18f*lift,y+.206f+.326f*lift,-.39f);
                    pos.y+=.014f*Mathf.Sin(3*life);
                    find.ShowOffering(pos,size*(done || !active?1:Ease(beat/.23f)),3*Mathf.Sin(2*life));
                }
                else if(game.Stories && i==0 && game.Submitted && (done || who>=0))
                    Charm(0,-.69f,y+.19f,.32f,active?.22f*Ease((beat-1.3f)/.42f):.22f);
                else if(game.Stories && trial && active){} // Juniper's prop is in the performance.
                else if(trial && active)
                {
                    cast.Prop(i==0?ShieldToken:Item,s*.485f,y+.307f,.437f,.425f*Ease(beat/.42f),-s*9);
                }
                else if((active || done || who>i) && (i==1 || game.Submitted))
                    cast.Prop(i==0?(game.Knight?ShieldToken:"seal"+game.Seen):Item,x-s*.268f,y+.026f+(active?.054f:0),.292f,
                        active?.263f:.18f,-s*16+9*Mathf.Sin(2*life));
                if(trial && active)
                {
                    if(game.Stories)Perform(i,y,beat,score.Match);
                    else HideAndPeek(s,y,beat);
                }
                int bank=i==0?game.Bank:game.OtherBank;
                if(!done && (who>i || active && verdict>1.65f))bank+=score.Gold;
                for(int j=0;j<Mathf.Min(5,(bank+69)/70);j++)
                    cast.Prop("hoard",x+s*.246f,y+.02f+j*.032f,.227f,.19f*progress,64*j);
                if(!active || score.Gold==0)continue;
                for(int j=0;j<(score.Match==80?10:5);j++)
                {
                    float f=(verdict-.75f-.109f*j)*.96f;
                    if(f<=0 || f>=1)continue;
                    cast.Prop("coin",s*Mathf.Lerp(.22f,1.26f,f),y+.06f+.54f*(1-f)+1.43f*f*(1-f),
                        .346f,.196f,26*j,630*f,52*j);
                }
                Stars(x,y+.56f,.08f,Ease((verdict-.65f)/.4f),.422f);
            }
            if(done)card.Line("Hoard totals   ·   Gold",$"You  {game.Bank}      Juniper  {game.OtherBank}","Next hunt   ·   Space");
            else if(who<0)card.Line(Elder,"Time to weigh your treasures!");
            else if(trial)
            {
                string dragon=who==0?"Ember   ·   You":"Juniper";
                if(game.Stories)card.Line(dragon,verdict<0?Cue[game.Guest]:who==0?game.Seen:JuniperLine(),
                    verdict<0?null:$"{points.Match} match + {points.Speed} speed = {points.Gold}");
                else if(verdict<0)card.Line(dragon,"Quick, Sir Pip! Duck!");
                else card.Line(dragon,ShieldLine(who),$"{points.Match} match + {points.Speed} speed = {points.Gold}");
            }
            else if(game.Paired && (who==1 || game.Submitted))
                card.PairVerdict(who==0?"Ember   ·   You":"Juniper",Title(Hue),who==0?game.MyColour:game.FriendColour,
                    Title(Outline),who==0?game.MyShape:game.FriendShape,
                    who==0?PairReason():PairTales[game.Prompt-ColourRound.PairStart],points);
            else card.Line(who==0?"Ember   ·   You":"Juniper",who==0?Verdict():Tales[game.Prompt],
                 $"{points.Match} match + {points.Speed} speed = {points.Gold}");
        }
        void OnApplicationPause(bool pause){if(!pause)SeeThrough();}
        protected override void OnDestroy()
        {
            link?.Dispose(); find?.Dispose(); base.OnDestroy();
        }
    }
}
