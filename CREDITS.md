# Bellworn credits

Bellworn is an original fantasy game. The cast, creatures, story, chambers, interface, spell effects, and music were created for this project. The title illustration and ten background paintings use generative image tools. The hero, the Choir, props, icons, close-up sets, and animated title are built with the procedural geometry and rendering code in this repository. Cinematic shots use animated geometry, lights, and cameras. Combat shots come from the game simulation.

## External production materials

| Material | Source | Use and terms |
|---|---|---|
| Small Cathedral | [Poly Haven](https://polyhaven.com/a/small_cathedral) | Studio lighting panorama in `art/models/small_cathedral_1k.hdr`, [CC0](https://polyhaven.com/license) |
| VS Chamber Orchestra 2 Community Edition | [Versilian Studios, Sam Gossner and Simon Dalzell](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) | Individual CC0 instrument notes in the original arrangements and sound design. The fetch script and file hashes are in `art/audio/`. |
| Cinzel | [The Cinzel Project Authors](https://github.com/NDISCOVER/Cinzel) | [SIL Open Font License 1.1](assets/fonts/OFL-cinzel.txt) |
| Barlow SemiBold | [The Barlow Project Authors](https://github.com/jpt/barlow) | [SIL Open Font License 1.1](assets/fonts/OFL-barlow.txt) |
| Spectral Italic | [The Spectral Project Authors](https://github.com/productiontype/Spectral) | [SIL Open Font License 1.1](assets/fonts/OFL-spectral.txt) |

The standalone HTML embeds the font licenses and attribution text. The licenses above apply to the individual materials listed.

## Production tools

The browser game uses Canvas 2D, Web Audio, and native HTML controls. The build uses esbuild. Blender Cycles renders the character animation sheets and the high-detail film. ImageMagick packs the sprite sheets. Node Canvas and Playwright capture gameplay and menus. NumPy, SciPy, SoundFile, SoXR, and pyloudnorm support the offline audio production. FFmpeg encodes the final audio and video.
