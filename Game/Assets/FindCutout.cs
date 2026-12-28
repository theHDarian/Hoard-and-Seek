using UnityEngine;

namespace Hoard
{
    // The four prepared atlas entries belong to Juniper. Ember's local entry
    // lives for one round, never modifies the atlas and has no file backing.
    public sealed class FindCutout : System.IDisposable
    {
        readonly Transform root;
        readonly SpriteRenderer picture;
        readonly SpriteRenderer[] trim=new SpriteRenderer[12];
        readonly Sprite[] images=new Sprite[4], masks=new Sprite[4];
        readonly Texture2D gold;
        Texture2D local,edgeTexture;
        Sprite offering,edgeSprite;
        public bool HasOffering=>offering!=null;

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
        public void SetOffering(byte[] rgba)
        {
            ClearOffering();
            if(!Available || rgba.Length!=Pigment.Side*Pigment.Side*4)return;
            Texture2D Make()
            {
                var tex=new Texture2D(Pigment.Side,Pigment.Side,TextureFormat.RGBA32,false);
                tex.wrapMode=TextureWrapMode.Clamp;
                tex.LoadRawTextureData(rgba);
                tex.Apply(false,true);
                return tex;
            }
            Sprite Cut(Texture2D tex)=>Sprite.Create(tex,new Rect(0,0,tex.width,tex.height),
                Vector2.one*.5f,tex.width,0,SpriteMeshType.FullRect);
            local=Make();
            offering=Cut(local);
            for(int i=0;i<rgba.Length;i+=4)
            {
                rgba[i]=255; rgba[i+1]=201; rgba[i+2]=76;
            }
            edgeTexture=Make();
            edgeSprite=Cut(edgeTexture);
        }
        public void ClearOffering()
        {
            if(!offering)return;
            if(picture && picture.sprite==offering)
            {
                root.gameObject.SetActive(false);
                picture.sprite=null;
                foreach(var layer in trim)layer.sprite=null;
            }
            Object.Destroy(offering); Object.Destroy(edgeSprite);
            Object.Destroy(local); Object.Destroy(edgeTexture);
            offering=edgeSprite=null; local=edgeTexture=null;
        }
        public void ShowOffering(Vector3 position,float scale,float tilt)
            =>Draw(offering,edgeSprite,position,scale,tilt);
        public void Show(int index,Vector3 position,float scale,float tilt)
            =>Draw(images[index],masks[index],position,scale,tilt);
        void Draw(Sprite detail,Sprite edge,Vector3 position,float scale,float tilt)
        {
            bool visible=Available && detail && scale>.005f;
            if(root.gameObject.activeSelf==visible && !visible)return;
            root.gameObject.SetActive(visible);
            if(!visible)return;
            picture.sprite=detail;
            foreach(var layer in trim)layer.sprite=edge;
            root.SetLocalPositionAndRotation(position,Quaternion.Euler(-10,0,tilt));
            root.localScale=scale*Vector3.one;
        }
        public void Dispose()
        {
            ClearOffering();
            if(root)Object.Destroy(root.gameObject);
            foreach(var image in images)if(image)Object.Destroy(image);
            foreach(var mask in masks)if(mask)Object.Destroy(mask);
            if(gold)Object.Destroy(gold);
        }
    }
}
