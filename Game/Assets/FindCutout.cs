using UnityEngine;

namespace Hoard
{
    // Each rectangle is a prepared find for the scripted dragon. No camera input.
    public sealed class FindCutout : System.IDisposable
    {
        readonly Transform root;
        readonly SpriteRenderer picture;
        readonly SpriteRenderer[] trim=new SpriteRenderer[12];
        readonly Sprite[] images=new Sprite[4], masks=new Sprite[4];
        readonly Texture2D gold;

        public FindCutout(Transform parent)
        {
            root=new GameObject("Juniper's find").transform;
            root.SetParent(parent,false);
            root.gameObject.SetActive(false);
            var atlas=Resources.Load<Texture2D>("Finds");
            if(!atlas || !atlas.isReadable)return;
            int w=atlas.width;
            gold=new Texture2D(w,atlas.height,TextureFormat.RGBA32,false);
            var pixels=atlas.GetPixels32();
            for(int i=0;i<pixels.Length;i++)pixels[i]=new Color32(255,201,76,pixels[i].a);
            gold.SetPixels32(pixels); gold.Apply(false,true);
            var boxes=new[]{new Rect(6,666,580,586),new Rect(638,662,612,558),
                            new Rect(30,0,540,651),new Rect(625,56,625,564)};
            for(int i=0;i<4;i++)
            {
                var box=boxes[i];
                float size=Mathf.Max(box.width,box.height);
                images[i]=Sprite.Create(atlas,box,Vector2.one*.5f,size,0,SpriteMeshType.FullRect);
                masks[i]=Sprite.Create(gold,box,Vector2.one*.5f,size,0,SpriteMeshType.FullRect);
            }
            SpriteRenderer Layer(string name,int order)
            {
                var layer=new GameObject(name).AddComponent<SpriteRenderer>();
                layer.transform.SetParent(root,false);
                layer.sortingOrder=order;
                return layer;
            }
            picture=Layer("Detail",2);
            for(int i=0;i<trim.Length;i++)
            {
                var edge=trim[i]=Layer("Gilt",1);
                float a=2*Mathf.PI*i/trim.Length;
                edge.transform.localPosition=new Vector3(Mathf.Cos(a),Mathf.Sin(a),0)*.014f;
            }
        }
        public bool Available=>picture!=null;
        public void Show(int index,Vector3 position,float scale,float tilt)
        {
            bool visible=Available && scale>.005f;
            root.gameObject.SetActive(visible);
            if(!visible)return;
            picture.sprite=images[index];
            foreach(var layer in trim)layer.sprite=masks[index];
            root.SetLocalPositionAndRotation(position,Quaternion.Euler(-10,0,tilt));
            root.localScale=scale*Vector3.one;
        }
        public void Dispose()
        {
            if(root)Object.Destroy(root.gameObject);
            foreach(var image in images)if(image)Object.Destroy(image);
            foreach(var mask in masks)if(mask)Object.Destroy(mask);
            if(gold)Object.Destroy(gold);
        }
    }
}
