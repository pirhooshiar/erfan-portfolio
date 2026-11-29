# 08 · Scene image prompts (for the cinematic homepage)

Use these in ChatGPT (or any AI image tool) to make the paintings for `07-cinematic-site-concept.md`. Save each image into `../website/scenes/` with the file name given (for example `scene-00.jpg` and `scene-00-m.jpg` for the phone version). The mockup (`../website/maison-story.html`) picks them up automatically.

## How to get a consistent look
1. **Make the hosts first** (prompt H below). Pick the best image. From then on, attach it to every scene prompt and say "same two people as the attached image."
2. Always paste the **style block** at the start of each prompt.
3. Make each scene twice: **landscape (16:9)** for laptops and **vertical (9:16)** for phones.
4. Ask for "no text, no letters, no logos." Real text is added by the website so it stays sharp and editable.
5. Our real product doesn't exist yet. Use the placeholder box below, then swap in real product photos later.

## Style block (paste first, every time)
```
Old-master oil painting in the spirit of 17th–18th century French and Dutch interior painting, but with modern people and a modern apartment. Visible brushstrokes, soft canvas texture, warm golden-hour light, gentle shadows. Palette: cream, soft peach, terracotta, espresso brown, antique gold. Calm, cosy, luxurious, warm. Cinematic composition with generous empty space for text. No text, no letters, no logos, no watermarks.
```

## Recurring elements
- **The hosts (H):** "A woman in her late twenties with dark wavy hair in a low bun and warm olive skin, wearing a loose cream linen dress; a man in his early thirties with short dark curly hair and a trimmed beard, wearing an open-collar rust linen shirt."
- **The product:** "a slim cream-coloured incense box with a small peach wax seal, and a simple round matte ceramic incense holder with one thin stick burning, a fine ribbon of smoke rising."
- **The house:** "a sunlit Parisian-style apartment: cream plaster walls, tall windows with linen curtains, herringbone wood floor, marble, brass details, a peach velvet curtain."

## Prompts

**H · The hosts (reference image)**
```
[style block] Portrait of two friends standing together in a sunlit Parisian-style apartment: [hosts description]. Relaxed, warm, confident expressions, three-quarter view. Square format.
```

**0 · The door** → `scene-00.jpg` / `scene-00-m.jpg`
```
[style block] The woman from the attached image pulls back a heavy peach velvet curtain, revealing a sunlit cream Parisian apartment behind her. A thin ribbon of incense smoke rises from a ceramic holder on a marble console. She glances back at the viewer with a slight smile. Empty space on the left (landscape) / top (vertical) for a headline.
```

**1 · The match** → `scene-01.jpg`
```
[style block] Extreme close-up of elegant hands striking a match and lighting one thin incense stick in a round matte ceramic holder. Dark warm background, the flame is the brightest point. Intimate, dramatic, Caravaggio-like light.
```

**2 · The smoke** → `scene-02.jpg`
```
[style block] Abstract: soft ribbons of incense smoke curling upward and filling the frame, lit warm gold from one side against a deep espresso background. Painterly, dreamy.
```

**3 · Dubai** → `scene-03.jpg`
```
[style block] Night. A luxurious modern living room inspired by a Gulf majlis: low cushioned seating, warm amber lamplight, a polished brass bakhoor burner with smoke rising, a small dish of oud wood chips and saffron threads on a brass tray, the incense box beside it. The man from the attached image relaxes on the cushions. Respectful, elegant, no costumes. Palette leans saffron amber and deep oud brown.
```

**4 · Kyoto** → `scene-04.jpg`
```
[style block] Early morning. A calm room with paper sliding screens, tatami mats, a pale hinoki wood bowl, a cup of steaming white tea, one incense stick burning in the ceramic holder. Soft misty light. The woman from the attached image kneels, reading. Minimal, serene. Palette leans pale hinoki wood and soft moss green.
```

**5 · Marrakech** → `scene-05.jpg`
```
[style block] Late afternoon in an inner courtyard with zellige tile walls, a small fountain, rose petals and fresh figs on a low table, the incense box and burning stick beside them. Warm dusty light. Both hosts share mint tea. Palette leans rose clay with a touch of deep teal tile.
```

**6 · Peach** → `scene-06.jpg`
```
[style block] Back in the sunlit Parisian apartment. Both hosts lounge on a cream linen sofa, laughing. A ceramic bowl of ripe white peaches on the coffee table, the incense box beside it, a stick burning. Golden-hour light pouring through tall windows. The happiest, warmest scene.
```

**7 · The scent map** → `scene-07.jpg`
```
Antique hand-drawn engraving on aged cream paper: a stylised world map with delicate ink lines showing routes between Kyoto, Dubai, Marrakech and Paris, small illustrated vignettes at each place (a hinoki branch, a brass burner, a rose, a peach). Sepia and faded terracotta ink, soft paper texture, foxed edges. No readable text.
```

**8 · The Starter Set** → `scene-08.jpg`
```
[style block] The incense box and ceramic holder displayed on a white marble plinth like a sculpture in a gallery, inside the sunlit apartment. A peach velvet curtain drapes behind. One stick burning. Reverent, museum-like light. Product centred, lots of empty space around it.
```

**9 · The guests** → `scene-09.jpg`
```
[style block] A cream wall with a salon-style arrangement of small gilded frames, each holding a painted portrait of a different modern, diverse young person smiling (friends of the house). Warm picture lights above.
```

**10 · Le Club** → `scene-10.jpg`
```
[style block] Night. View from inside the apartment through a tall open window onto a deep dusk-purple sky full of stars. A few stars connect with fine golden lines into a constellation shaped like a peach branch. A stick of incense burns on the windowsill.
```

**11 · Asked before lighting** → `scene-11.jpg`
```
[style block] Looking up through branches of a peach tree heavy with ripe peaches toward a warm apricot-to-rose sunset sky. The branches frame the edges, leaving the centre open and calm.
```

**12 · Goodnight** → `scene-12.jpg`
```
[style block] Both hosts stand at a tall window at dusk, seen from behind, the city rooftops glowing beyond. Incense smoke drifts up toward the top of the frame. Peaceful ending. Empty space at the top for a logo.
```

## After generating
- Check every image for odd hands, extra fingers and accidental letters.
- Export as JPG, about 2000 px wide (landscape) or 1200 px wide (vertical), then compress (for example with squoosh.app) to under about 300 KB each.
- Scene video transitions (phase B) come later, from these same images.
