Shader "Tanmi/ToonLit"
{
    Properties
    {
        _BaseMap ("Base Map", 2D) = "white" {}
        _BaseColor ("Base Color", Color) = (1,1,1,1)
        _Steps ("Toon Steps", Range(1,6)) = 3
        _OutlineWidth ("Outline Width", Range(0,0.02)) = 0.008
        _OutlineColor ("Outline Color", Color) = (0.10,0.21,0.15,1)
        _FireflyTint ("Firefly Tint", Color) = (0.96,0.88,0.37,1)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }

        // ---- 描边通道 ----
        Pass
        {
            Name "Outline"
            Cull Front
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _OutlineWidth;
                float4 _OutlineColor;
            CBUFFER_END
            struct A { float4 pos:POSITION; float3 n:NORMAL; };
            struct V { float4 cs:SV_POSITION; };
            V vert(A a){
                V o;
                float3 p = a.pos.xyz + a.n * _OutlineWidth;
                o.cs = TransformObjectToHClip(p);
                return o;
            }
            half4 frag(V i):SV_Target { return _OutlineColor; }
            ENDHLSL
        }

        // ---- 卡通主通道 ----
        Pass
        {
            Name "ToonLit"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                float4 _BaseColor;
                float _Steps;
                float4 _FireflyTint;
            CBUFFER_END
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct A { float4 pos:POSITION; float3 n:NORMAL; float2 uv:TEXCOORD0; };
            struct V { float4 cs:SV_POSITION; float2 uv:TEXCOORD0; float3 nws:TEXCOORD1; };
            V vert(A a){
                V o;
                o.cs = TransformObjectToHClip(a.pos.xyz);
                o.uv = TRANSFORM_TEX(a.uv, _BaseMap);
                o.nws = TransformObjectToWorldNormal(a.n);
                return o;
            }
            half4 frag(V i):SV_Target{
                Light l = GetMainLight();
                float ndl = saturate(dot(normalize(i.nws), l.direction));
                float steps = max(1, floor(_Steps));
                float toon = floor(ndl * steps) / steps;
                toon = clamp(toon + 0.28, 0, 1);
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                half3 col = tex.rgb * _BaseColor.rgb * toon;
                col = lerp(col, col * _FireflyTint.rgb, 0.06);
                return half4(col, tex.a * _BaseColor.a);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
