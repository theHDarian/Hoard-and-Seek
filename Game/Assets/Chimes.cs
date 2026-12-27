using UnityEngine;

namespace Hoard
{
    // Cosmetic cues consume the same elapsed time as the puppets. No callbacks
    // can mutate a score or send a move. Late spectators skip past events.
    public sealed class Chimes
    {
        public static float Gain {get;private set;}=1;
        readonly AudioSource click,wind;
        readonly AudioSource[] piles=new AudioSource[2];
        readonly AudioClip parcel,treasure,wings;
        int round=-1,lastBeat=-1;
        bool paid,finale;

        public Chimes(Transform board)
        {
            AudioSource Source(string name,float x,bool inWorld)
            {
                var node=new GameObject(name);
                node.transform.SetParent(board,false);
                node.transform.localPosition=new Vector3(x,180,-115);
                var source=node.AddComponent<AudioSource>();
                source.playOnAwake=false;
                source.spatialBlend=inWorld?1:0;
                source.dopplerLevel=0;
                source.minDistance=1.65f;
                source.maxDistance=5f;
                source.rolloffMode=AudioRolloffMode.Linear;
                return source;
            }
            click=Source("Book clasp",0,false);
            click.pitch=1.55f;
            wind=Source("Valley",0,true);
            piles[0]=Source("Ember's hoard",-460,true);
            piles[1]=Source("Juniper's hoard",460,true);
            parcel=Resources.Load<AudioClip>("Parcel");
            treasure=Resources.Load<AudioClip>("Treasure");
            wings=Resources.Load<AudioClip>("Wings");
            wind.loop=true;
            wind.clip=Resources.Load<AudioClip>("Breeze");
            Volumes();
            if(wind.clip)wind.Play();
        }

        void Volumes()
        {
            wind.volume=.23f*Gain;
            click.volume=.35f*Gain;
            foreach(var p in piles)p.volume=.85f*Gain;
        }
        public void Toggle(){Gain=Gain>0?0:1;Volumes();}
        public void SetActive(bool active)
        {
            if(active && wind.clip && !wind.isPlaying)wind.Play();
            else if(!active){round=-1;lastBeat=-1;}
        }
        public void Press()
        {
            if(Gain>0 && parcel)click.PlayOneShot(parcel,.66f);
        }
        public void Cue(Snapshot s,int focus,float elapsed)
        {
            if(round!=s.round){round=s.round;lastBeat=-1;finale=false;}
            if(focus>=0)
            {
                var audio=piles[focus];
                var o=s.players[focus].offering;
                if(focus!=lastBeat)
                {
                    lastBeat=focus;
                    paid=false;
                    audio.pitch=focus==0?1.04f:.96f;
                    if(elapsed<.56f && parcel && !string.IsNullOrEmpty(o?.label))audio.PlayOneShot(parcel,.74f);
                }
                if(!paid && elapsed>=1.4f)
                {
                    paid=true;
                    if(elapsed<2.25f && treasure && o!=null && o.gold>0)
                        audio.PlayOneShot(treasure,o.match==80?1f:.73f);
                }
            }
            if(!finale && s.phase=="award" && s.final)
            {
                finale=true;
                if(lastBeat==1 && wings)
                {
                    var winner=piles[s.players[1].bank>s.players[0].bank?1:0];
                    winner.PlayOneShot(wings,.78f);
                }
            }
        }
    }
}
