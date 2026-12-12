# CelLit

English · [한국어](README.ko.md)

**CelLit is a toon shading plugin for Unreal Engine 5.7.** It softens unwanted shadows on a character’s face while projecting hair shadows along the light direction. Separate controls shape the highlights on hair and eyes.

[UE 5.7 plugin](https://github.com/shjh3117/UE_CelLit/tree/develop/5.7/CelLit) · [Implementation details](https://github.com/shjh3117/UE_CelLit/blob/develop/5.7/README.md#implementation-details) · [Version guide](#version-guide)

https://github.com/user-attachments/assets/c5684bb8-bc8e-4f75-a79a-8e4123d7cd17

## Rendering examples

| Directional and local lights | Character lighting | Lumen GI |
| :---: | :---: | :---: |
| ![Directional and local lights](https://github.com/user-attachments/assets/077770e0-ea57-47f9-b962-0aaa62f3939f) | ![Character lighting](https://github.com/user-attachments/assets/aad34a84-4583-4663-95b8-fe996ba64eed) | ![Lumen GI](https://github.com/user-attachments/assets/9ffe03fd-7709-45d9-a56f-cf544e2c52fa) |

| Hair shadows on the face | Hair highlights | Eye highlights |
| :---: | :---: | :---: |
| ![Hair shadows on the face](https://github.com/user-attachments/assets/bcaa6517-4533-41be-b76a-11cc427843b0) | ![Hair highlights](https://github.com/user-attachments/assets/d79964ec-bb45-44f2-86ae-02df69b80e8f) | ![Eye highlights](https://github.com/user-attachments/assets/d6b29fb0-2329-416f-be9c-d3238663e7d0) |

CelLit uses Virtual Shadow Maps (VSM) to reduce facial self-shadowing. A post-process pass draws outlines from the depth buffer, and materials control which pixels receive them.

## Get the UE 5.7 plugin

```sh
git clone --single-branch --branch develop/5.7 https://github.com/shjh3117/UE_CelLit.git
```

The plugin is in the `CelLit/` folder. **Turn off Substrate Material in Project Settings.**

| Compatibility | UE 5.7 plugin |
| --- | --- |
| Supported | Directional and local lights, Lumen GI, PBR, VSM |
| Unsupported | Substrate, Path Tracing, MegaLights, Lumen Reflections |
| Tested on | MacBook Air (M4) |

## Version guide

| Unreal Engine | Branch | Contents |
| --- | --- | --- |
| **5.7.1** | [develop/5.7](https://github.com/shjh3117/UE_CelLit/tree/develop/5.7) | [Toon shading plugin](https://github.com/shjh3117/UE_CelLit/tree/develop/5.7/CelLit) |
| 5.8.4 | [develop/5.8](https://github.com/shjh3117/UE_CelLit/tree/develop/5.8) | [Experimental desktop demo](https://github.com/shjh3117/UE_CelLit/tree/develop/5.8/Demo) requiring a source build of the custom CelLit engine |
| 5.6.0 | [develop/5.6](https://github.com/shjh3117/UE_CelLit/tree/develop/5.6) | [UE 5.6 plugin](https://github.com/shjh3117/UE_CelLit/tree/develop/5.6/CelLit) |
