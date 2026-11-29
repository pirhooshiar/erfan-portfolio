# 09 · The film: shot list for the scroll-driven homepage

> **How the Pear site really works:** its "transitions" are short AI-generated video clips (a hand reaching in, a branch being grafted, a curtain swinging into the lens). The site plays each clip forward and backward as you scroll. The website is the projector; **the clips are the film.** This doc is the film plan; `../website/film.html` is the projector.

## 1. Direction: no characters, the peach is the hero

Decision: **no people.** The camera follows the peach: from the tree, through the fall, into the house, and *inside the peach itself*, where the scent lives.

Why this is better:
- **AI video is much better at objects than people.** No odd hands, no faces changing from shot to shot. Fewer failed attempts means it's cheaper.
- **The product and the peach stay the star.** Nobody watches an actor instead of the brand.
- **It's original.** Pear's film leans on classical figures; ours is a single continuous camera journey.

**Painting style:** 18th-century French Rococo oil painting (Fragonard, Boucher): peach, cream, powder blue and gold, soft golden light, visible brushstrokes. The world is French and painterly even without characters: orchards, gilded salons, marble and silk.

## 2. The trick that makes it seamless

Every clip is made from **two pictures: a first frame and a last frame.** You ask the AI video tool to animate from one to the other. Video tools that support first and last frames (Kling, Runway, Luma, Google Veo and others) can do this.

**The last frame of each clip is the first frame of the next.** That's why it feels like one unbroken camera move, with no cuts.

Make each keyframe as an image first (style block below), then animate between them. Make everything twice: landscape (16:9) for laptops and vertical (9:16) for phones.

**Style block for every keyframe:**
```
18th-century French Rococo oil painting in the spirit of Fragonard and Boucher. Visible brushstrokes, soft canvas texture, warm golden-hour light. Palette: peach, cream, powder blue, soft gold, warm espresso shadows. Dreamy, luxurious, romantic. No people, no hands, no text, no letters, no logos.
```

## 3. Shot list

Keyframes are `K01, K02…`. Each clip goes from one keyframe to the next. Save clips as `s01.mp4` … `s13.mp4` in `../website/clips/` (vertical versions in `../website/clips-m/`).

| Clip | From → to | What happens (motion prompt for the video tool) | On screen | Interaction |
|---|---|---|---|---|
| **s01** The orchard | K01 → K02 | Wide: a sunlit Rococo peach orchard, blossom drifting, powder-blue sky. The camera glides slowly between the branches toward one glowing, perfect peach. | "Some temptations are *worth it.*" | Scroll |
| **s02** The pick | K02 → K03 | Close-up of the peach on its branch, leaves trembling in a breeze. The stem strains, then snaps. | "Go on." | **Drag down to pick** |
| **s03** The fall | K03 → K04 | Slow motion: the peach falls, tumbling past leaves and blossom. The camera falls with it, and through the leaves we glimpse a cream house with an open window below. | none | Scroll |
| **s04** La Maison | K04 → K05 | The peach drops through the open window and lands softly on a silver platter on a marble table in a gilded, sunlit salon. | "It fell into *the right house.*" | Scroll |
| **s05** Into the peach | K05 → K06 | The camera pushes in until the velvety skin fills the frame; the skin parts and we dive into glowing golden flesh: a warm, luminous amber tunnel. | "Go *inside.*" | **Drag to dive in** |
| **s06** The scent | K06 → K07 | Inside, the golden fibres loosen into swirling ribbons of golden smoke, which rise and open into a powder-blue sky with soft clouds. | "And the scent *escaped.*" | Scroll |
| **s07** The map | K07 → K08 | The clouds settle onto an antique engraved map on aged paper; golden ink routes draw themselves from Paris to Marrakech, Dubai and Kyoto. | "Scents from *around the world.*" | Scroll |
| **s08** Dubai | K08 → K09 | The map dissolves like powder into an empty night room inspired by a Gulf majlis: low cushions, a brass burner with smoke rising, oud chips and saffron on a tray. | "Your apartment, *but make it Dubai.*" | Add to bag |
| **s09** Kyoto | K09 → K10 | Smoke drifts across the frame and clears into a calm morning room: paper screens, tatami, a hinoki bowl, white tea steaming. | "Quiet, *like snowfall.*" | Add to bag |
| **s10** Marrakech | K10 → K11 | Rose petals blow across and reveal a zellige courtyard: a small fountain, roses, figs, a glass of mint tea. | "Rose, fig *& golden dust.*" | Add to bag |
| **s11** The ingredients | K11 → K12 | A still life comes alive: oud chips, saffron threads, rose petals and peach slices lift into the air, swirl together and form a single incense stick (our version of Pear's builders). | "Smells expensive. *Isn't.*" | Scroll |
| **s12** The Starter Set | K12 → K13 | The incense box rests on a marble pedestal under a gallery light; its silk ribbon unties itself, the lid lifts, a stick lights in the ceramic holder. | The Starter Set · $34 | **Add to bag** |
| **s13** Goodnight | K13 → K01 | Night falls in the salon; the stars outside connect into a peach constellation; the incense smoke curls up and becomes the orchard leaves of the first shot, so the film loops. | "Light *one?*" + Le Club + email | Sign up |

**Respect rule (unchanged):** the Dubai, Kyoto and Marrakech rooms are shown through objects, architecture and ritual. No "Orientalist" clichés.

## 4. Production checklist
1. **Make the 13 keyframes** (K01–K13), landscape and vertical. Do K02, K03 and K05 carefully: the peach must look the same in all of them. Attach the best peach image as a reference every time.
2. **Animate the 13 clips** from keyframe to keyframe, 3–5 seconds each.
3. Put the clips in `../website/clips/` (vertical in `clips-m/`) and run `../website/tools/clips-to-frames.sh`, or send the clips and Claude converts them. The film page picks them up automatically.
4. Until a clip exists, the film page shows that shot as a storyboard card, so the page already works as an animatic.

## 5. Budget reality
- Image and video tools run on monthly subscriptions or credits. Expect several attempts per clip.
- Alternatively, a freelance AI-video artist can produce the film from this shot list. Show them this doc and the Pear video.
- **Start with s01–s06** (orchard → pick → fall → house → into the peach → the scent). That's the hook, and the rest can follow.
