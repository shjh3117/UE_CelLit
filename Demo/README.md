# CelLit — Experimental Demo (WIP)

English | [한국어](README.ko.md)

**Light / Optics / Radiance**

A small, editable desktop Unreal Engine showcase of the independent CelLit renderer. This is an informal public work-in-progress demo, not the earlier 5.7 material/shader plugin.

There is no formal CelLit version, Developer Preview release, or packaged game at this stage. The purpose is to share development progress and let interested developers try the current implementation. Features and compatibility may change.

![Gallery — actual CelLit game viewport](Screenshots/gallery.png)

## Requirements and setup

- Windows, D3D12 SM6, a GPU/driver with hardware ray tracing and inline triangle-hit support. Verified on GeForce RTX 5060 Ti.
- CelLit source engine based on UE 5.8.4, **develop** at commit [ca019b62322db28da9b1cc3cd19d7536bb853e8b](https://github.com/shjh3117/UnrealEngine/commit/ca019b62322db28da9b1cc3cd19d7536bb853e8b).
- Visual Studio 2022 C++ build tools and the appropriate Windows SDK if building the engine.

This demo repository contains no modified Unreal Engine source or editor binaries. For Unreal Engine source access, follow the [official Epic Games Unreal Engine on GitHub guide](https://www.unrealengine.com/ue-on-github).

Build the pinned source engine according to its README. For example, in a new authorized engine checkout:

```powershell
git clone --branch develop --single-branch https://github.com/shjh3117/UnrealEngine.git
Set-Location UnrealEngine
git checkout ca019b62322db28da9b1cc3cd19d7536bb853e8b
.\Setup.bat
.\GenerateProjectFiles.bat
.\Engine\Build\BatchFiles\Build.bat UnrealEditor Win64 Development -WaitMutex
.\Engine\Build\BatchFiles\Build.bat ShaderCompileWorker Win64 Development -WaitMutex
```

Then use the demo project with that engine, not a stock Launcher editor. From the Demo folder:

```powershell
.\Launch-Demo.ps1 -EngineRoot "C:\Path\To\UnrealEngine"
.\Launch-Demo.ps1 -EngineRoot "C:\Path\To\UnrealEngine" -Mode Game -Scene Gallery
```

Alternatively run the required UnrealEditor.exe directly with CelLitDemo.uproject, -d3d12 -sm6, and optionally -game. The project is already configured for CelLit. No additional project C++ module or external asset plugin needs to be compiled. The engine-side CelLitTools plugin is required.

## Scenes

| Map | Exhibits |
| --- | --- |
| L_Gallery | Open-air gallery with a mirror sphere, clear dielectric sphere, two-tone sculpture, colored lighting and reflected architecture. |
| L_LightLab | Four identical porcelain samples with warm/cool direction groups and slatted occluders. |
| L_OpticsLab | Mirror vs satin, IOR 1.46 vs 1.82, rough metal and diffuse receivers, emissive/color cards. |

![Light lab](Screenshots/light-lab.png)

![Optics lab](Screenshots/optics-lab.png)

In the editor, open a map in Content/CelLitDemo/Maps and use the ordinary Lit perspective viewport. Each map includes an Overview camera and Player Start; pilot the Overview camera if the default editor framing differs. Project Settings > Engine > CelLit controls the renderer (restart after changing it).

Exhibits are organized into Outliner folders. Select an optical exhibit and edit its CelLit Optical Material component in Details. This controls the uniform secondary-ray record. Assign and edit the actual UE material for the primary visible surface. Do not overlap reserved Custom Primitive Data slots 20–32 with unrelated data. The glass uses an opaque carrier mesh rather than UE's native translucent-material pass.

## Game controls (Development)

| Key | Action |
| --- | --- |
| W / A / S / D, mouse | Fly / look with the UE DefaultPawn |
| E / Q | Move up / down |
| 1–8 | Final, base color, world normal, metallic/roughness/AO, ray visibility, ray hit ID, mesh GI, optical contribution |
| G | Toggle mesh GI |
| O | Toggle optical paths |
| P | Toggle FPS display |
| J / K / L | Gallery / Light Lab / Optics Lab |
| Home | Restart the current level |
| ~ | UE console |

The keys use project-local Development DebugExecBindings. They are not a Shipping UI. Key 1 restores final shading after inspecting buffers. The test harness verified keys 1, 5, G, O, J, K and L, including travel back to Gallery.

## Validation

The three maps and five additional feature-isolation views passed eight standalone screenshot runs at 1280 x 720. The editor passed 21 logged checks including persistent settings, real actor picking, automatic transmission edits, PIE start/stop and opening all three maps. Each tested process exited normally.

| Comparison | Pixels changed (max RGB delta > 3) |
| --- | ---: |
| Optics enabled vs disabled | 229,131 |
| Mesh GI view enabled vs disabled | 414,596 |
| Live editor transmission change | 106,270 |
| Return to original editor view after PIE | 0 |
| Gallery return after map travel | 0 |

The Light Lab ray visibility view contained 134,709 black and 318,655 white pixels. These are functional pixel checks, not a reproducible maximum-FPS benchmark. The capture runs were capped at 60 FPS; the interactive project itself does not set a frame cap.

![Ray visibility](Screenshots/shadow-visibility.png)

![Mesh GI](Screenshots/mesh-gi.png)

![Optical contribution](Screenshots/optical-contribution.png)

![Editor selection](Screenshots/editor-selected.png)

[Detailed measured results](Scripts/results.json).

## Quest 3 Native Vulkan validation

| Platform | Status |
|---|---|
| Windows / D3D12 SM6 | Unreal Engine demo verified |
| Meta Quest 3 / Vulkan | Core rendering algorithms verified on-device |
| Quest 3 / Unreal Engine Android | Stereo rendering observed in a separate experimental build |
| OpenXR | Native multiview experiments in progress |

CelLit's core rendering algorithms, including two-tone shading, hardware ray tracing, reflection, refraction, and mesh GI, have been validated on Meta Quest 3 (Adreno 740) using native Vulkan.

![Actual Quest 3 GPU output: final shading, optics disabled, mesh GI and ray visibility](Screenshots/quest3-native-comparison.png)

*Actual GPU readback from Quest 3, Android 14. Each panel is a 256 × 144 native Vulkan render enlarged for comparison. The native test adapts the pinned CelLit surface shader math to a small seven-instance triangle-mesh scene; it is not an Unreal Engine APK or a headset-display capture.*

| On-device check | Result |
|---|---|
| BLAS / TLAS, known ray hit and miss | PASS |
| Direction-group lighting, Fresnel and total internal reflection | PASS |
| Valid mesh GI records | 7 / 7 |
| Optics enabled vs disabled (max RGB delta > 3) | 22,617 changed pixels |
| Mesh GI enabled vs disabled (max RGB delta > 3) | 22,818 changed pixels |
| Ray visibility | 6,513 occluded black / 16,305 visible white pixels |
| Repeated float4 output buffer | Bit-identical |

[Quest 3 native test results](Scripts/quest3-native-results.json). These results demonstrate shader portability on the tested GPU, not full Unreal Engine Android support or a frame-rate benchmark.

### Separate Quest 3 engine experiment

As of December 12, 2026, an Android APK built from the [experimental engine revision](https://github.com/shjh3117/UnrealEngine/commit/879643942c188b21facfb59392eb85b8f2d42472) recorded surface IDs for both eyes and ran native multiview postprocessing on Quest 3. Use the engine revision in the setup instructions for the Windows demo.

- With fixed foveated rendering (FFR) off, sampled surface IDs matched at 1×1, 4×4 and adaptive rates. At 2×2, one sample had only a raster ID.
- At FFR Medium, three samples had mismatched IDs and 65 had only raster IDs.
- Cooperative shading compiled. Stereo HDR equivalence and performance still need on-device testing.

## Reproduce and regenerate

The .umap and .uasset files are included, so regeneration is not required to play. The authored assets are simple material graphs, original bitmap signage and arrangements of engine-provided BasicShapes references. No copied engine mesh files or legacy character assets are needed.

Scripts/CreateDemo.py creates all three levels and their materials/signs in a **new empty project** configured like this project, with CelLitTools and PythonScriptPlugin enabled. It refuses to overwrite existing demo assets. Use a built source engine:

```powershell
& "C:\Path\To\UnrealEngine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "C:\EmptyDemo\CelLitDemo.uproject" -run=pythonscript -script="C:\Path\To\CreateDemo.py" -NullRHI -unattended
```

The generator creates its original sign textures in Saved, which is ignored by Git. ValidateDemoEditor.py exercises the existing maps without saving test edits. Run it with -ExecutePythonScript=<absolute script path> -unattended -d3d12 -sm6 in a disposable copy. CaptureDemo.py and ValidateKeys.py provide Windows Python harnesses for game-view captures and targeted input checks. The capture script requires Pillow; both accept --editor, --project and --output. For example:

```powershell
python Scripts\CaptureDemo.py --editor "C:\Path\To\UnrealEngine\Engine\Binaries\Win64\UnrealEditor.exe" --output C:\CelLitCaptures --map OpticsLab --tag optics --mode 0
```

## Current limitations

This experimental public demo deliberately precedes the Composition and mobile milestones. Output is the raw experimental CelLit preview without complete tone mapping, color management, AA, atmospheric scattering, fog, HDR presentation or all UE postprocessing. Some optical edges/secondary normals and roughness estimates are approximate. GI is sampled per frame, secondary-ray materials remain uniform per mesh, and full material graph evaluation at secondary hits is not implemented. Native translucency, Nanite, Substrate, complex dynamic meshes, Android/Quest 3 engine runtime and XR are outside this demo's support envelope. Preview/capture fallback may use stock UE, and full interactive tool coverage is not established. This project has not been packaged or independently tested on another user's machine.

Do not redistribute engine source or editor binaries outside their applicable Unreal Engine licensing permissions. The original project license is in the repository root; the engine assets/runtime remain subject to their own terms.
