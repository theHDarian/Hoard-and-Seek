using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

namespace Hoard
{
    // Read the tiny HSD1 asset written by Art/forge.py. Positions use +Z
    // toward the viewer in the art tools, so Unity reflects Z and winding.
    public sealed class Theatre : IDisposable
    {
        struct Pose
        {
            public Vector3 position,scale;
            public Quaternion rotation;
            public static Pose Rest=>new Pose{scale=Vector3.one,rotation=Quaternion.identity};
            public Pose(BinaryReader r)
            {
                position=Point(r);
                rotation=new Quaternion(-Short(r),-Short(r),Short(r),Short(r)).normalized;
                scale=new Vector3(Short(r),Short(r),Short(r));
            }
            public static Pose Mix(Pose a,Pose b,float t)=>new Pose{
                position=Vector3.Lerp(a.position,b.position,t),
                rotation=Quaternion.Lerp(a.rotation,b.rotation,t),
                scale=Vector3.Lerp(a.scale,b.scale,t)};
        }
        sealed class Clip
        {
            readonly Pose[][] tracks;
            readonly int frames;
            public readonly float Seconds;
            public Clip(BinaryReader r,int joints)
            {
                Seconds=r.ReadSingle(); frames=r.ReadByte();
                tracks=new Pose[joints][];
                int n=r.ReadByte();
                for(int i=0;i<n;i++)
                {
                    int slot=r.ReadByte();
                    var data=tracks[slot]=new Pose[r.ReadByte()];
                    for(int k=0;k<data.Length;k++)data[k]=new Pose(r);
                }
            }
            public Pose Sample(int bone,float progress)
            {
                var track=tracks[bone];
                if(track==null)return Pose.Rest;
                if(track.Length==1)return track[0];
                float f=progress*frames;
                int i=Mathf.Min(frames-1,(int)f);
                return Pose.Mix(track[i],track[i+1],f-i);
            }
        }
        sealed class Actor
        {
            public readonly string Name;
            public readonly Mesh Geometry;
            readonly Transform[] joints;
            readonly Vector3[] origin;
            readonly Pose[] current,source;
            readonly Dictionary<string,Clip> clips=new Dictionary<string,Clip>();
            readonly Transform body;
            string last;
            float start;
            public Actor(BinaryReader r,Transform parent,Material material)
            {
                Name=r.ReadString();
                int n=r.ReadByte(),vertices=r.ReadInt32(),indices=r.ReadInt32(),animations=r.ReadByte();
                var mesh=Geometry=new Mesh{name=Name};
                var points=new Vector3[vertices];
                var normals=new Vector3[vertices];
                var colours=new Color32[vertices];
                var weights=new BoneWeight[vertices];
                var faces=new int[indices];
                var bind=new Matrix4x4[n];
                origin=new Vector3[n];
                joints=new Transform[n];
                current=new Pose[n]; source=new Pose[n];
                if(animations>0)body=Node(parent,Name);
                var pivots=new Vector3[n];
                for(int i=0;i<n;i++)
                {
                    string label=r.ReadString();
                    int ancestor=r.ReadSByte();
                    var pivot=pivots[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),-r.ReadSingle());
                    origin[i]=ancestor<0?pivot:pivot-pivots[ancestor];
                    bind[i]=Matrix4x4.Translate(-pivot);
                    if(!body)continue;
                    joints[i]=Node(ancestor<0?body:joints[ancestor],label);
                    joints[i].localPosition=origin[i];
                    current[i]=Pose.Rest;
                }
                for(int i=0;i<vertices;i++)
                {
                    points[i]=Point(r);
                    normals[i]=new Vector3(r.ReadSByte(),r.ReadSByte(),-r.ReadSByte())/127f;
                    colours[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                    weights[i]=new BoneWeight{boneIndex0=r.ReadByte(),weight0=1};
                }
                for(int i=0;i<indices;i+=3)
                {
                    faces[i]=r.ReadUInt16();faces[i+2]=r.ReadUInt16();faces[i+1]=r.ReadUInt16();
                }
                mesh.vertices=points;mesh.normals=normals;mesh.colors32=colours;mesh.triangles=faces;
                if(!body){mesh.UploadMeshData(true);return;}
                for(int i=0;i<animations;i++)clips.Add(r.ReadString(),new Clip(r,n));
                mesh.bindposes=bind;mesh.boneWeights=weights;
                var skin=body.gameObject.AddComponent<SkinnedMeshRenderer>();
                skin.sharedMesh=mesh;skin.bones=joints;skin.rootBone=joints[0];
                skin.localBounds=new Bounds(new Vector3(0,2,0),new Vector3(6,6,5));
                skin.quality=SkinQuality.Bone1;
                Paint(skin,material);
                body.gameObject.SetActive(false);
            }
            public void Hide(){if(body && body.gameObject.activeSelf)body.gameObject.SetActive(false);}
            public Transform Joint(string name)=>Array.Find(joints,j=>j.name==name);
            public void Show(Vector3 position,float size,float yaw,string act,float at,bool once)
            {
                if(!body.gameObject.activeSelf){body.gameObject.SetActive(true);last=null;}
                Place(body,position,size,yaw);
                if(last!=act)
                {
                    start=last==null?Time.unscaledTime-1:Time.unscaledTime;
                    Array.Copy(current,source,current.Length);
                    last=act;
                }
                var clip=clips[act];
                float progress=Mathf.Max(0,at)/clip.Seconds;
                progress=once?Mathf.Clamp01(progress):Mathf.Repeat(progress,1);
                float fade=Mathf.SmoothStep(0,1,(Time.unscaledTime-start)/.215f);
                for(int i=0;i<joints.Length;i++)
                {
                    var p=clip.Sample(i,progress);
                    if(fade<1)p=Pose.Mix(source[i],p,fade);
                    current[i]=p;
                    joints[i].SetLocalPositionAndRotation(origin[i]+p.position,p.rotation);
                    joints[i].localScale=p.scale;
                }
            }
        }

        readonly Dictionary<string,Actor> actors=new Dictionary<string,Actor>();
        readonly List<MeshFilter> pieces=new List<MeshFilter>();
        readonly Material material;
        public readonly Transform Stage;
        int count;
        public Theatre(Transform parent)
        {
            Stage=Node(parent,"Festival");
            material=new Material(Resources.Load<Shader>("Lantern")){name="Lantern paint",enableInstancing=true};
            Load("Menagerie");
        }
        public Transform Joint(string name,string joint)=>actors[name].Joint(joint);
        public void Hide(string name)=>actors[name].Hide();
        public void Load(string resource)
        {
            var asset=Resources.Load<TextAsset>(resource);
            using var r=new BinaryReader(new MemoryStream(asset.bytes,false));
            if(r.ReadUInt32()!=0x31445348)throw new InvalidDataException("Unknown cast");
            int models=r.ReadByte();
            for(int i=0;i<models;i++)
            {
                var actor=new Actor(r,Stage,material);
                actors.Add(actor.Name,actor);
            }
            if(r.BaseStream.Position!=r.BaseStream.Length)throw new InvalidDataException("Incorrect cast length");
            Resources.UnloadAsset(asset);
        }
        static float Short(BinaryReader r)=>r.ReadInt16()/4096f;
        static Vector3 Point(BinaryReader r)=>new Vector3(Short(r),Short(r),-Short(r));
        static Transform Node(Transform parent,string label)
        {
            var t=new GameObject(label).transform;
            t.SetParent(parent,false);
            return t;
        }
        static void Paint(Renderer r,Material m)
        {
            r.sharedMaterial=m;
            r.shadowCastingMode=ShadowCastingMode.Off;
            r.receiveShadows=false;
            r.lightProbeUsage=LightProbeUsage.Off;
            r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        }
        static void Place(Transform t,Vector3 position,float size,float yaw,float pitch=0,float roll=0)
        {
            t.SetLocalPositionAndRotation(position,Quaternion.Euler(-pitch,-yaw,roll));
            t.localScale=Vector3.one*size;
        }
        public void Begin(bool collector)
        {
            count=0;
            actors[collector?"hunter":"collector"].Hide();
        }
        public void Play(string name,string act,float time,float x,float y,float z,float size,float yaw,bool once=false)
            =>actors[name].Show(new Vector3(x,y,-z),size,yaw,act,time,once);
        public void Prop(string name,float x,float y,float z,float size,float yaw=0,float pitch=0,float roll=0)
        {
            if(size<.003f)return;
            if(count==pieces.Count)
            {
                var t=Node(Stage,"Treasure");
                pieces.Add(t.gameObject.AddComponent<MeshFilter>());
                Paint(t.gameObject.AddComponent<MeshRenderer>(),material);
            }
            var piece=pieces[count++];
            if(!piece.gameObject.activeSelf)piece.gameObject.SetActive(true);
            var mesh=(actors.TryGetValue(name,out Actor model)?model:actors["glint"]).Geometry;
            if(piece.sharedMesh!=mesh)piece.sharedMesh=mesh;
            Place(piece.transform,new Vector3(x,y,-z),size,yaw,pitch,roll);
        }
        public void End()
        {
            for(int i=count;i<pieces.Count && pieces[i].gameObject.activeSelf;i++)pieces[i].gameObject.SetActive(false);
        }
        public void Dispose()
        {
            // Scene unload can destroy the board before Hunt.OnDestroy.
            if(Stage)Object.Destroy(Stage.gameObject);
            foreach(var a in actors.Values)Object.Destroy(a.Geometry);
            Object.Destroy(material);
        }
    }
}
