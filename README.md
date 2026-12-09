# Floor-exercise contact corrections: review previews

Before: shlomorsh/desk-break `8d475aa476b2c0e9ec6d09d8558faf17161e19ef`.
After: source correction commit `396c707` on `RWPCM/desk-break`, branch `codex/floor-exercise-contact-fixes`.

Each MP4 shows the same exercise, timing, camera, lighting, and dark-stained material side by side. Left: upstream. Right: rebuilt source port. The display material is applied equally for contrast; it is not part of the contribution. Review clips are rendered at 10 fps from the 30 fps animations.

- [Double knee hug](knees-to-chest-hug.mp4): hands follow knees during the hold and rocking.
- [Prone opposite arm and leg lift](prone-opposite-lift.mp4): the inactive arm rests on the floor.
- [Gentle cobra](gentle-cobra.mp4): palms lie flat while the torso rises.

The animations were built with the unchanged upstream `library/build_library.py`, using Blender 5.3.0. Exercise IDs, instructions, beats and holds are unchanged. `validation-summary.json` records per-frame contact measurements and loop endpoint comparisons. Wrist-to-knee distance measures joint origins, not skin-to-skin separation. Cobra's floor-gap metric alone does not establish palm orientation; compare the previews.

To recreate the frames after rebuilding either revision:

```sh
blender -b --python library/build_library.py
blender -b --python render_previews.py -- --blend library/exercises.blend --metadata library/exercises.json --output previews
```

Animation/model attribution: Shlomy Reshef, Desk Break (MIT). See the upstream LICENSE. Preview rendering helper provided under MIT.

These review assets are kept on a separate fork branch so MP4s are not added to the upstream source PR.
