using UnityEngine;

namespace Hoard
{
    // The ceremony follows server time, including the point where a late
    // spectator joins. Animation is cosmetic. It never advances the match.
    public sealed class Ceremony
    {
        readonly Theatre cast;
        readonly Chimes chimes;
        public Ceremony(Theatre theatre,Chimes foley){cast=theatre;chimes=foley;}
        const float X=4.04f;
        static readonly string[] Cast={"ember","juniper"};
        static string Token(string icon)=>icon!=null && icon.StartsWith("seal",System.StringComparison.Ordinal)?
            icon:icon switch{
                "apple" or "mug" or "book" or "crown" or "rod" or "ring" or "paddle" or "disc"=>icon,
                _=>"glint"
            };
        static string Response(Offering o)=>o==null?"idle":
            o.status=="Strong"?"joy":o.status=="Partial"?"proud":o.status=="Absent"?"sulk":"idle";

        public void Draw(RoomSeat r,double now,bool compact)
        {
            var s=r.State;
            float time=Time.unscaledTime;
            int focus=s.phase=="reveal"?r.Revealing:-1;
            float beat=focus<0?0:Mathf.Max(0,(s.elapsed-focus*s.beat)*.001f+(float)(now-r.Updated));
            chimes.Cue(s,focus,beat);
            bool award=s.phase=="award";
            bool closed=r.Phase==RoomSeat.Checking || r.Phase==RoomSeat.Review;
            var gift=focus>=0?s.players[focus].offering:null;
            bool inspect=focus>=0?beat<.75f:closed;
            bool accept=gift!=null && gift.gold>0;
            var stage=cast.Stage;
            stage.localScale=Vector3.one*(compact?81:105);
            stage.localPosition=new Vector3(0,compact?204:114,-95);
            stage.localRotation=Quaternion.Euler(-14,0,0);
            cast.Begin(s.interpret);
            string elder=s.interpret?"collector":"hunter";
            string act=inspect?"inspect":focus<0?"idle":accept?"approve":"puzzle";
            float lean=focus<0?0:Mathf.Sin(Mathf.PI*Mathf.Clamp01(beat/1.45f));
            float dir=focus<0?0:2*focus-1;
            cast.Prop("dais",0,.28f,-.42f,1.29f);
            cast.Play(elder,act,focus<0?time:beat,dir*.133f*lean,.28f,-.42f+lean*.19f,1.06f,dir*(17+8*lean));
            for(int i=0;i<2;i++)
            {
                var player=s.players[i];
                int side=i*2-1;
                float x=X*side;
                bool win=award && s.final && player.bank>=s.players[1-i].bank;
                bool onStage=i==focus;
                float at=time+i*.8f;
                string pose="idle";
                if(win)pose="joy";
                else if(award)pose=player.offering?.gold>0?"proud":Response(player.offering);
                else if(onStage)
                {
                    pose=inspect?"proud":Response(gift);
                    at=Mathf.Max(0,beat-.75f);
                }
                else if(player.locked && !player.shown || player.ready)pose="hope";
                else if(player.shown)pose=Response(player.offering)=="joy"?"proud":Response(player.offering);
                cast.Prop(i==0?"rose":"laurel",x,0,0,1.09f);
                cast.Play(Cast[i],pose,at,x,0,0,.91f,-side*(onStage?12:24),onStage && !inspect);
                float inner=x-side*1.13f;
                if(player.locked && !player.shown)cast.Prop("parcel",inner,.028f,.867f,.665f,-side*19);
                var offering=player.offering;
                if(offering!=null && !string.IsNullOrEmpty(offering.label))
                {
                    float grow=onStage?Mathf.SmoothStep(0,1,beat*3):1;
                    float lift=onStage?.32f+.18f*Mathf.Sin(time*2.4f):0;
                    string token=Token(offering.icon);
                    cast.Prop(token,inner-(onStage?side*.21f:0),.028f+lift+(token=="glint"?.4f:0),onStage?1.04f:.873f,
                        (onStage?.947f:.636f)*grow,-side*17+13*Mathf.Sin(time*1.95f));
                }
                int piles=Mathf.Min(5,(player.bank+69)/70);
                for(int j=0;j<piles;j++)
                    cast.Prop("hoard",x+side*1.13f,.073f+j*.115f,.551f,.799f,j*61);
                if(onStage && accept && !inspect)
                {
                    int coins=gift.match==80?10:5;
                    for(int j=0;j<coins;j++)
                    {
                        float t=(beat-.77f-.086f*j)*1.16f;
                        if(t<0 || t>=1)continue;
                        float y=.24f+1.26f*(1-t)+4.1f*t*(1-t);
                        cast.Prop("coin",side*Mathf.Lerp(1.62f,5.08f,t),y,1.25f,.603f,j*27,t*570,j*28);
                    }
                }
                if(onStage && accept && !inspect || win)
                {
                    for(int j=0;j<8;j++)
                    {
                        float progress=Mathf.Repeat((onStage?beat:time)*.92f+j*.213f,1);
                        float angle=j*2.4f;
                        float radius=1.44f+.565f*progress;
                        cast.Prop("glint",x+Mathf.Sin(angle)*radius,2f+Mathf.Cos(angle)*radius*.926f,.17f,
                            Mathf.Sin(progress*Mathf.PI)*.43f,0,0,time*54+j*15);
                    }
                }
            }
            if(compact && s.offline)
            {
                var pick=Festival.Sample(Festival.Request(s.round,true),s.choice);
                cast.Prop(pick.Icon,-5.19f,-4.18f,1.36f,2.24f,18*Mathf.Sin(time*1.9f));
            }
            cast.End();
        }
    }
}
