Shader "Hoard/Lantern"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Name "Paint"
            Tags { "LightMode"="SRPDefaultUnlit" }
            // The fine wings, crests and open book have two visible sides.
            Cull Off
            ZWrite On
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Paint
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            struct Vertex
            {
                float4 position : POSITION;
                float3 normal : NORMAL;
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Pixel
            {
                float4 position : SV_POSITION;
                half3 normal : TEXCOORD0;
                half4 dye : COLOR;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Pixel Vert(Vertex v)
            {
                Pixel o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.position=TransformObjectToHClip(v.position.xyz);
                o.normal=TransformWorldToViewDir(TransformObjectToWorldNormal(v.normal),true);
                o.dye=v.color;
                return o;
            }
            half4 Paint(Pixel p) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(p);
                half3 n=normalize(p.normal);
                half3 sun=normalize(half3(-.55,.77,.64));
                half d=saturate(dot(n,sun)*.56+.5);
                half edge=pow(saturate(1-abs(n.z)),3);
                half3 glow=lerp(half3(.53,.46,.59),half3(1.13,1.08,1.02),smoothstep(.02,1.,d));
                glow+=half3(.06,.092,.125)*max(0.,n.x-.3*n.y);
                half3 colour=p.dye.rgb*glow+half3(.28,.22,.14)*edge*max(0.,n.y+.3);
                half spec=pow(saturate(dot(n,normalize(sun+half3(0.,0.,1.)))),34);
                colour+=spec*lerp(.042,.55,p.dye.a);
                colour=saturate(lerp(colour,p.dye.rgb,.64*step(.94,p.dye.a)));
                #ifndef UNITY_COLORSPACE_GAMMA
                    colour=SRGBToLinear(colour);
                #endif
                return half4(colour,1);
            }
            ENDHLSL
        }
    }
}
